(function () {
  const treeDataElement = document.getElementById("tree-view-data");
  const nodesDictElement = document.getElementById("nodes-dict");
  const svgElement = document.getElementById("tree-view-svg");

  if (!treeDataElement || !nodesDictElement || !svgElement) {
    return;
  }

  let data = JSON.parse(treeDataElement.textContent);
  let allNodes = JSON.parse(nodesDictElement.textContent);

  const nodeSize = 20;
  const ROW_HEIGHT = 20;
  const ATTR_START_Y = 18;
  const ATTR_LINE_HEIGHT = 17;
  const NODE_BOTTOM_PADDING = 8;

  let selectedNodeId = null;

  data.expanded = data.expanded ?? true;
  data.children = [];

  if (Array.isArray(data.children_ids)) {
    for (const childId of data.children_ids) {
      const sourceChild = allNodes[childId];
      if (!sourceChild) continue;

      const childClone = structuredClone(sourceChild);
      childClone.expanded = false;
      childClone.children = [];
      data.children.push(childClone);
    }
  }

  function emptySvg() {
    d3.select("#tree-view-svg").selectAll("*").remove();
  }

  function calculateSvgHeight(nodes) {
    if (!nodes.length) return ROW_HEIGHT * 3;

    const lastNode = nodes[nodes.length - 1];
    return lastNode.yPos + getNodeHeight(lastNode) + ROW_HEIGHT + 80;
  }

  function calculateSvgWidth(nodes, nodeSize) {
    let maxWidth = 350;

    for (const node of nodes) {
      const label = (node.data.name || "").toString();
      maxWidth = Math.max(
        maxWidth,
        nodeSize * (node.depth + 2) + 10 * label.length
      );

      if (node.data.expanded) {
        for (const [k, v] of Object.entries(node.data.data || {})) {
          const line = `${k}: ${v}`;
          maxWidth = Math.max(
            maxWidth,
            nodeSize * (node.depth + 2) + 8 * line.length
          );
        }
      }
    }

    return maxWidth + 60;
  }

  function isCycle(childId, hierarchyNode) {
    let current = hierarchyNode;

    while (current) {
      if (current.data.id === childId) return true;
      current = current.parent;
    }

    return false;
  }

  function populateNodeChildren(node) {
    const ids = node.data.children_ids || [];
    node.data.children = [];

    for (const childId of ids) {
      const sourceChild = allNodes[childId];
      if (!sourceChild) continue;

      const childClone = structuredClone(sourceChild);
      childClone.expanded = false;
      childClone.children = [];

      if (isCycle(childId, node)) {
        childClone.name = `${childClone.name} ↺`;
        childClone.is_cycle = true;
      }

      node.data.children.push(childClone);
    }
  }

  function hasExpandableContent(nodeData) {
    const hasChildren =
      Array.isArray(nodeData.children_ids) && nodeData.children_ids.length > 0;
    const hasAttrs = Object.keys(nodeData.data || {}).length > 0;
    return hasChildren || hasAttrs;
  }

  function getNodeHeight(node) {
    const attrs = Object.entries(node.data.data || {});
    if (!node.data.expanded || attrs.length === 0) {
      return ROW_HEIGHT;
    }

    return Math.max(
      ROW_HEIGHT,
      ATTR_START_Y + (attrs.length - 1) * ATTR_LINE_HEIGHT + 22 + NODE_BOTTOM_PADDING
    );
  }

  function findPathToNode(targetId) {
  if (!targetId || !data) return null;

  const visited = new Set();

  function dfs(nodeData, path) {
    if (!nodeData || visited.has(nodeData.id)) return null;
    visited.add(nodeData.id);

    const nextPath = [...path, nodeData.id];
    if (nodeData.id === targetId) return nextPath;

    for (const childId of nodeData.children_ids || []) {
      const child = allNodes[childId];
      if (!child) continue;

      const result = dfs(child, nextPath);
      if (result) return result;
    }

    return null;
  }

  return dfs(data, []);
}

function ensurePathExpanded(path) {
  if (!Array.isArray(path) || path.length === 0) return;

  let current = data;
  current.expanded = true;

  for (let i = 1; i < path.length; i++) {
    const nextId = path[i];

    if (!Array.isArray(current.children)) {
      current.children = [];
    }

    let nextNode = current.children.find(child => child.id === nextId);

    if (!nextNode) {
      const sourceNode = allNodes[nextId];
      if (!sourceNode) return;

      nextNode = structuredClone(sourceNode);
      nextNode.expanded = false;
      nextNode.children = [];
      current.children.push(nextNode);
    }

    nextNode.expanded = true;
    current = nextNode;
  }
}

  function render() {
    emptySvg();

    if (!data || Object.keys(data).length <= 1) return;

    const root = d3.hierarchy(data);

    let currentY = 0;
    root.eachBefore(d => {
      d.yPos = currentY;
      currentY += getNodeHeight(d);
    });

    const nodes = root.descendants();
    const links = root.links();

    const svg = d3.select("#tree-view-svg")
      .attr("width", calculateSvgWidth(nodes, nodeSize))
      .attr("height", calculateSvgHeight(nodes))
      .style("font", "14px sans-serif")
      .style("display", "block")
      .style("overflow", "visible");

    svg.append("g")
      .attr("fill", "none")
      .attr("stroke", "#999")
      .selectAll("path")
      .data(links)
      .join("path")
      .attr("d", d => `
        M${d.source.depth * nodeSize},${d.source.yPos + ROW_HEIGHT}
        V${d.target.yPos + ROW_HEIGHT}
        h${nodeSize}
      `);

    const selectNode = (event, d) => {
      event.stopPropagation();
      GraphObserver.publish("node-selected", { id: d.data.id }, "tree");
    };

    const toggleExpand = (event, d) => {
      event.stopPropagation();

      if (!hasExpandableContent(d.data)) return;

      d.data.expanded = !d.data.expanded;

      const hasChildren =
        Array.isArray(d.data.children_ids) && d.data.children_ids.length > 0;

      if (d.data.expanded) {
        if (hasChildren) {
          populateNodeChildren(d);
        }
      } else {
        d.data.children = [];
      }

      render();
    };

  const node = svg.append("g")
  .selectAll("g")
  .data(nodes)
  .join("g")
  .classed("tree-view-node", true)
  .attr("data-node-id", d => d.data.id)
  .attr("transform", d => `translate(0,${d.yPos + ROW_HEIGHT})`);

  node.filter(d => hasExpandableContent(d.data))
  .append("rect")
  .attr("x", d => d.depth * nodeSize + 4)
  .attr("y", -10)
  .attr("width", 16)
  .attr("height", 16)
  .attr("fill", "white")
  .attr("fill-opacity", 0)
  .style("pointer-events", "all")
  .style("cursor", "pointer")
  .on("click", toggleExpand);

  node.filter(d => hasExpandableContent(d.data))
  .append("rect")
  .attr("x", d => d.depth * nodeSize + 6)
  .attr("y", -4)
  .attr("width", 11)
  .attr("height", 3)
  .attr("fill", "#999")
  .style("pointer-events", "none");

  node.filter(d => hasExpandableContent(d.data) && !d.data.expanded)
  .append("rect")
  .attr("x", d => d.depth * nodeSize + 10)
  .attr("y", -8)
  .attr("width", 3)
  .attr("height", 11)
  .attr("fill", "#999")
  .style("pointer-events", "none");

  node.append("text")
  .attr("dy", "0.32em")
  .attr("x", d => d.depth * nodeSize + 20)
  .style("cursor", "pointer")
  .style("font-weight", d => d.data.id === selectedNodeId ? "700" : "400")
  .text(d => d.data.name || "")
  .on("click", selectNode);

  node.filter(d => d.data.expanded)
  .each(function (d) {
    const attrs = Object.entries(d.data.data || {});
    const x = d.depth * nodeSize + 20;

    const text = d3.select(this)
      .append("text")
      .attr("x", x)
      .attr("y", ATTR_START_Y)
      .attr("class", "tree-attrs");

    attrs.forEach(([k, v], i) => {
    let value = String(v ?? "");

    if (value.length > 20) {
      value = value.slice(0, 20) + "...";
    }

    text.append("tspan")
      .attr("x", x)
      .attr("dy", i === 0 ? "0" : `${ATTR_LINE_HEIGHT}px`)
      .text(`${k}: ${value}`);
  });
  });

  requestAnimationFrame(() => {
    const svgNode = svg.node();
    if (!svgNode) return;

    const bbox = svgNode.getBBox();

    svg
      .attr("width", Math.ceil(bbox.x + bbox.width + 40))
      .attr("height", Math.ceil(bbox.y + bbox.height + 60));
  });
  }

  if (typeof GraphObserver !== "undefined" && GraphObserver.subscribe) {
  GraphObserver.subscribe("node-selected", ({ id }, source) => {
    selectedNodeId = id;

    if (!id || source === "tree") {
      render();
      return;
    }

    const path = findPathToNode(id);
    if (!path) {
      render();
      return;
    }

    ensurePathExpanded(path);
    render();

    requestAnimationFrame(() => {
      const selectedElement = document.querySelector(
        `#tree-view-svg .tree-view-node[data-node-id="${id}"]`
      );

      if (selectedElement) {
        selectedElement.scrollIntoView({
          behavior: "smooth",
          block: "center"
        });
      }
    });
  });
}

  render();
})();