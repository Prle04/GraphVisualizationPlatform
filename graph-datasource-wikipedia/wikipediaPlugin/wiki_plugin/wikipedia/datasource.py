import requests
from collections import deque
from typing import List, Set, Dict, Tuple

from graphVisualization.api.model.graphClass import Graph, Node
from graphVisualization.api.services.plugin import DataSourcePlugin

WIKIPEDIA_API = "https://en.wikipedia.org/api/rest_v1/page/summary/"
WIKIPEDIA_ACTION_API = "https://en.wikipedia.org/w/api.php"


class WikipediaDatasource(DataSourcePlugin):

    def name(self) -> str:
        return "Wikipedia Datasource"

    def identifier(self) -> str:
        return "datasource_wikipedia"

    def load(self, start: str, depth: int = 2, max_links_per_page: int = 30, **kwargs) -> Graph:
        """
        Loads a graph from Wikipedia starting from a seed article.

        :param start: The title of the Wikipedia article to start from (e.g. "Python (programming language)")
        :param depth: How many hops deep to crawl from the seed. Default is 2.
                      depth=1 -> seed + its links
                      depth=2 -> seed + its links + their links
                      depth=3 -> one more level 
        :param max_links_per_page: Max number of outgoing links to follow per page. Default 30.
        :return: A directed Graph where nodes are Wikipedia articles and edges are links between them.
        """
        g = Graph(directed=True)

        # BFS state
        # queue holds (article_title, current_depth)
        queue: deque = deque()
        queue.append((start, 0))
        enqueued: Set[str] = {start}

        # Track visited so we don't re-scrape the same article
        visited: Set[str] = set()

        # Store raw links per page BEFORE we know which ones become nodes
        scraped_links: Dict[str, List[str]] = {}

        session = requests.Session()
        session.headers.update({"User-Agent": "graph-datasource-wikipedia/0.1"})

        while queue:
            title, current_depth = queue.popleft()
            enqueued.discard(title)

            if title in visited:
                continue
            visited.add(title)

            # Fetch article summary and links
            node_data, links = self._fetch_article(session, title, max_links_per_page)

            if node_data is None:
                continue

            node = Node(identifier=title, data=node_data)
            g.add_node(node)
            scraped_links[title] = links

            if current_depth < depth:
                for link_title in links:
                    if link_title not in visited and link_title not in enqueued:
                        queue.append((link_title, current_depth + 1))
                        enqueued.add(link_title)

        # Now add edges — only between nodes that actually exist in the graph
        for from_title, links in scraped_links.items():
            if from_title not in g.nodes:
                continue
            for to_title in links:
                if to_title in g.nodes and to_title != from_title:
                    g.outgoing[from_title][to_title] = 1.0
                    g.incoming[to_title][from_title] = 1.0

        session.close()
        # print(f"Loaded graph with {len(g.nodes)} nodes and {self._count_mutual_edges(g)} mutual edges.")
        return g

    def _fetch_article(self, session: requests.Session, title: str, max_links: int) -> Tuple[dict, List[str]]:
        """
        Fetches a Wikipedia article's summary data and its internal wiki links.

        :return: (node_data dict, list of linked article titles) or (None, []) on failure
        """
        try:
            encoded_title = title.replace(" ", "_")
            summary_resp = session.get(
                WIKIPEDIA_API + encoded_title,
                timeout=8
            )
            if summary_resp.status_code != 200:
                return None, []

            summary = summary_resp.json()

            node_data = {
                "title":       summary.get("title", title),
                "description": summary.get("description", ""),
                "extract":     summary.get("extract", "")[:100],  
                "url":         summary.get("content_urls", {}).get("desktop", {}).get("page", ""),
                "thumbnail":   summary.get("thumbnail", {}).get("source", "") if summary.get("thumbnail") else "",
            }

        except requests.RequestException:
            return None, []

        links = self._fetch_links(session, title, max_links)

        return node_data, links

    def _fetch_links(self, session: requests.Session, title: str, max_links: int) -> List[str]:
        """
        Uses MediaWiki API to extract outgoing links in the main/article namespace.
        """
        try:
            params = {
                "action": "query",
                "format": "json",
                "prop": "links",
                "titles": title,
                "plnamespace": 0,
                "pllimit": min(max_links, 500),
            }

            links: List[str] = []
            seen: Set[str] = set()

            while len(links) < max_links:
                resp = session.get(WIKIPEDIA_ACTION_API, params=params, timeout=8)
                if resp.status_code != 200:
                    break

                data = resp.json()
                pages = data.get("query", {}).get("pages", {})

                for page in pages.values():
                    for item in page.get("links", []):
                        linked_title = item.get("title")
                        if not linked_title or linked_title == title or linked_title in seen:
                            continue
                        seen.add(linked_title)
                        links.append(linked_title)
                        if len(links) >= max_links:
                            break
                    if len(links) >= max_links:
                        break

                cont = data.get("continue")
                if not cont or len(links) >= max_links:
                    break

                params.update(cont)
                params["pllimit"] = min(max_links - len(links), 500)

            return links

        except (requests.RequestException, ValueError):
            return []

    def _count_mutual_edges(self, g: Graph) -> int:
        """
        Counts how many edges are bidirectional (A->B and B->A both exist).
        Each mutual pair is counted once.
        """
        count = 0
        counted = set()
        for from_id in g.outgoing:
            for to_id in g.outgoing[from_id]:
                if (to_id, from_id) not in counted:
                    if to_id in g.outgoing and from_id in g.outgoing[to_id]:
                        count += 1
                        counted.add((from_id, to_id))
        return count