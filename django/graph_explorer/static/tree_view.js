const treeDataElement = document.getElementById("tree-view-data");
const nodesDictElement = document.getElementById("nodes-dict");

if (treeDataElement && nodesDictElement) {
let data = JSON.parse(treeDataElement.textContent);
let allNodes = JSON.parse(nodesDictElement.textContent);

data.children = [];
if (data.children_ids) {
  for (const childId of data.children_ids) {
    const childClone = structuredClone(allNodes[childId]);
    childClone.expanded = false;
    childClone.children = [];
    data.children.push(childClone);
  }
}

function emptySvg() {
  d3.select("#tree-view-svg").selectAll("*").remove();
}

function getYOffset(node) {
  try {
    return node.data.expanded ? Object.keys(node.data.data || {}).length + 1 : 1;
  } catch {
    return 1;
  }
}

function calculateSvgHeight(nodes, nodeSize) {
  if (!nodes.length) return nodeSize * 2;
  const maxIndex = Math.max(...nodes.map(n => n.index));
  const maxNode = nodes.find(n => n.index === maxIndex);
  return (maxIndex + Object.keys(maxNode.data.data || {}).length + 1) * nodeSize + nodeSize;
}

function calculateSvgWidth(nodes, nodeSize) {
  let maxWidth = 350;
  for (const node of nodes) {
    const label = (node.data.name || "").toString();
    maxWidth = Math.max(maxWidth, nodeSize * (node.depth + 2) + 10 * label.length);
    if (node.data.expanded) {
      for (const [k, v] of Object.entries(node.data.data || {})) {
        const line = `${k}: ${v}`;
        maxWidth = Math.max(maxWidth, nodeSize * (node.depth + 2) + 8 * line.length);
      }
    }
  }
  return maxWidth + 40;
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
    const childClone = structuredClone(allNodes[childId]);
    childClone.expanded = false;
    childClone.children = [];

    if (isCycle(childId, node)) {
      childClone.name = `${childClone.name} ↺`;
      childClone.children_ids = [];
      childClone.is_cycle = true;
    }

    node.data.children.push(childClone);
  }
}

function render() {
  emptySvg();
  if (!data || Object.keys(data).length <= 1) return;

  const nodeSize = 20;
  const root = d3.hierarchy(data).eachBefore(
    ((i, offset) => d => {
      if (d.index === undefined) {
        i += offset;
        offset = getYOffset(d);
        d.index = i;
      }
    })(0, 0)
  );

  const nodes = root.descendants();
  const width = calculateSvgWidth(nodes, nodeSize);
  const height = calculateSvgHeight(nodes, nodeSize);

  const svg = d3.select("#tree-view-svg")
    .attr("width", width)
    .attr("height", height)
    .attr("style", "font: 14px sans-serif;");

  svg.append("g")
    .attr("fill", "none")
    .attr("stroke", "#999")
    .selectAll()
    .data(root.links())
    .join("path")
    .attr("d", d => `
      M${d.source.depth * nodeSize},${d.source.index * nodeSize + nodeSize}
      V${d.target.index * nodeSize + nodeSize}
      h${nodeSize}
    `);

  const toggleExpand = (event, d) => {
    if (d.data.is_cycle) return;
    d.data.expanded = !d.data.expanded;
    if (d.data.expanded) populateNodeChildren(d);
    else d.data.children = [];
    render();
  };

  const node = svg.append("g")
    .selectAll()
    .data(nodes)
    .join("g")
    .classed("tree-view-node", true)
    .attr("transform", d => `translate(0,${d.index * nodeSize + nodeSize})`)
    .on("click", (ev, d) => toggleExpand(ev, d));

  node.append("rect")
    .attr("x", d => d.depth * nodeSize + 4)
    .attr("width", 11)
    .attr("height", 3)
    .attr("fill", d => ((d.data.children_ids || []).length > 0 ? "#999" : null));

  node.filter(d => !d.data.expanded && (d.data.children_ids || []).length > 0)
    .append("rect")
    .attr("x", d => d.depth * nodeSize + 8)
    .attr("y", -4)
    .attr("width", 3)
    .attr("height", 12)
    .attr("fill", "#999");

  node.append("text")
    .attr("dy", "0.32em")
    .attr("x", d => d.depth * nodeSize + 20)
    .text(d => d.data.name);

  node.filter(d => d.data.expanded)
    .append("text")
    .attr("dy", "1.6em")
    .attr("x", d => d.depth * nodeSize + 20)
    .attr("class", "tree-attrs")
    .text(d => {
      let s = "";
      for (const [k, v] of Object.entries(d.data.data || {})) {
        s += `${k}: ${v}\n`;
      }
      return s;
    });
}

render();
}