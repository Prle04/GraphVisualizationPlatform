import requests
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from typing import List, Set, Dict, Tuple, Optional

from graphVisualization.api.model import Graph, Node
from graphVisualization.api.services.plugin import DataSourcePlugin

WIKIPEDIA_API = "https://en.wikipedia.org/api/rest_v1/page/summary/"
WIKIPEDIA_ACTION_API = "https://en.wikipedia.org/w/api.php"

MAX_WORKERS = 10  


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
        :param max_links_per_page: Max number of outgoing links to follow per page. Default 30.
        :return: A directed Graph where nodes are Wikipedia articles and edges are links between them.
        """
        g = Graph(directed=True)

        visited: Set[str] = set()
        scraped_links: Dict[str, List[str]] = {}

        # BFS level by level so we can batch-fetch each frontier in parallel
        current_frontier: List[str] = [start]
        visited.add(start)

        with requests.Session() as session:
            session.headers.update({"User-Agent": "graph-datasource-wikipedia/0.1"})

            for current_depth in range(depth + 1):
                if not current_frontier:
                    break

                # Fetch all articles in this BFS level in parallel
                results = self._fetch_articles_parallel(session, current_frontier, max_links_per_page)

                next_frontier: List[str] = []

                for title, (node_data, links) in results.items():
                    if node_data is None:
                        continue

                    node = Node(identifier=title, data=node_data)
                    g.add_node(node)
                    scraped_links[title] = links

                    if current_depth < depth:
                        for link_title in links:
                            if link_title not in visited:
                                visited.add(link_title)
                                next_frontier.append(link_title)

                current_frontier = next_frontier

        # Add edges only between nodes that exist in the graph
        for from_title, links in scraped_links.items():
            if from_title not in g.nodes:
                continue
            for to_title in links:
                if to_title in g.nodes and to_title != from_title:
                    if to_title not in g.outgoing.get(from_title, {}):
                        g.add_edge(from_title, to_title, weight=1.0)

        return g

    def _fetch_articles_parallel(
        self,
        session: requests.Session,
        titles: List[str],
        max_links: int,
    ) -> Dict[str, Tuple[Optional[dict], List[str]]]:
        """
        Fetches multiple articles concurrently using a thread pool.
        Returns a dict mapping title -> (node_data, links).
        """
        results: Dict[str, Tuple[Optional[dict], List[str]]] = {}

        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            future_to_title = {
                executor.submit(self._fetch_article, session, title, max_links): title
                for title in titles
            }
            for future in as_completed(future_to_title):
                title = future_to_title[future]
                try:
                    results[title] = future.result()
                except Exception:
                    results[title] = (None, [])

        return results

    def _fetch_article(
        self, session: requests.Session, title: str, max_links: int
    ) -> Tuple[Optional[dict], List[str]]:
        """
        Fetches a Wikipedia article's summary data and its internal wiki links.

        Node data includes:
          - Strings : title, description, extract, url
          - Integers: word_count, revision_id
          - Datetimes: last_modified

        :return: (node_data dict, list of linked article titles) or (None, []) on failure
        """
        try:
            encoded_title = title.replace(" ", "_")
            summary_resp = session.get(
                WIKIPEDIA_API + encoded_title,
                timeout=8,
            )
            if summary_resp.status_code != 200:
                return None, []

            summary = summary_resp.json()

            
            full_extract: str = summary.get("extract", "")
            word_count: int = len(full_extract.split()) if full_extract else 0
            revision_id: int = summary.get("revision", 0)     

            raw_ts: str = summary.get("timestamp", "")
            try:
                last_modified: datetime = datetime.fromisoformat(raw_ts.replace("Z", "+00:00")).replace(tzinfo=None)
            except (ValueError, AttributeError):
                last_modified: datetime = datetime(1970, 1, 1)

            node_data = {
                "title":       summary.get("title", title),
                "description": summary.get("description", ""),
                "extract":     full_extract[:50],
                "url":         summary.get("content_urls", {}).get("desktop", {}).get("page", ""),
                "word_count":  word_count,
                "revision_id": revision_id,
                "last_modified": last_modified,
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
        counted: Set[Tuple[str, str]] = set()
        for from_id in g.outgoing:
            for to_id in g.outgoing[from_id]:
                if (to_id, from_id) not in counted:
                    if to_id in g.outgoing and from_id in g.outgoing[to_id]:
                        count += 1
                        counted.add((from_id, to_id))
        return count