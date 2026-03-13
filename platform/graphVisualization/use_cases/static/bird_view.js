window.addEventListener("graph-ready", function (event) {

  const { svgId } = event.detail;
  if (svgId !== "bird-svg") return;

  const mainData = window.__graphData["d3-svg"];
  const birdData = window.__graphData["bird-svg"];
  if (!mainData) return;

  birdData?.simulation?.stop();

  const birdSvgEl = document.getElementById("bird-svg");
  const birdSvg = d3.select(birdSvgEl);
  const birdG = birdSvg.select("g");

  const graphArea = document.querySelector(".graph-area");

  function getNodeId(n) {
    return typeof n === "object" ? n.id : n;
  }

  const posById = Object.fromEntries(mainData.nodes.map(n => [n.id, n]));

  function getNodeCenter(nodeId) {
    const p = posById[nodeId];
    if (!p) return { x: 0, y: 0 };

    const nodeEl = birdG.selectAll(".node-group")
      .filter(d => d.id === nodeId)
      .node();

    if (nodeEl) {
      const centerZero = nodeEl.querySelector("circle, ellipse");
      if (centerZero) {
        return { x: p.x, y: p.y };
      }

      const bbox = nodeEl.getBBox();
      return {
        x: p.x + bbox.width / 2,
        y: p.y + bbox.height / 2
      };
    }

    return { x: p.x, y: p.y };
  }

  function syncPositions() {
    birdG.selectAll(".node-group")
      .attr("transform", d => {
        const p = posById[d.id];
        return p ? `translate(${p.x},${p.y})` : null;
      });

    birdG.selectAll("line")
      .attr("x1", d => getNodeCenter(getNodeId(d.source)).x)
      .attr("y1", d => getNodeCenter(getNodeId(d.source)).y)
      .attr("x2", d => getNodeCenter(getNodeId(d.target)).x)
      .attr("y2", d => getNodeCenter(getNodeId(d.target)).y);
  }

  syncPositions();

  function updateBounds() {

    const bbox = birdG.node().getBBox();
    const padding = 40;

    const minX = bbox.x - padding;
    const minY = bbox.y - padding;
    const width = bbox.width + padding * 2;
    const height = bbox.height + padding * 2;

    birdSvgEl.setAttribute(
      "viewBox",
      `${minX} ${minY} ${width} ${height}`
    );

    return { minX, minY, maxX: minX + width, maxY: minY + height };
  }

  let bounds = updateBounds();

  birdSvg.selectAll(".bird-viewport").remove();

  const birdContainer = document.querySelector(".bird-view");

  const birdW = birdContainer.clientWidth || 240;
  const birdH = birdContainer.clientHeight || 150;

  const viewBoxW = bounds.maxX - bounds.minX;
  const viewBoxH = bounds.maxY - bounds.minY;

  const birdScale = Math.min(birdW / viewBoxW, birdH / viewBoxH);

  const viewport = birdSvg.append("rect")
    .attr("class", "bird-viewport")
    .attr("fill", "rgba(255,255,100,0.08)")
    .attr("stroke", "#ffe600")
    .attr("stroke-width", 2 / birdScale)
    .attr("rx", 3 / birdScale)
    .style("pointer-events", "none");

  function updateViewport({ transform, mainWidth, mainHeight }) {

    const { k, x, y } = transform;

    const padding = 10;
    const w = (mainWidth - padding * 2) / k;
    const h = (mainHeight - padding * 2) / k;

    const rectX = -x / k;
    const rectY = -y / k;

    const clampedX = Math.max(bounds.minX, rectX);
    const clampedY = Math.max(bounds.minY, rectY);

    const clampedRight = Math.min(bounds.maxX, rectX + w);
    const clampedBottom = Math.min(bounds.maxY, rectY + h);

    viewport
      .attr("x", clampedX)
      .attr("y", clampedY)
      .attr("width", Math.max(0, clampedRight - clampedX))
      .attr("height", Math.max(0, clampedBottom - clampedY));
  }

  mainData.simulation.on("tick.bird", syncPositions);

  updateViewport({
    transform: d3.zoomIdentity,
    mainWidth: graphArea.clientWidth,
    mainHeight: graphArea.clientHeight
  });

  GraphObserver.subscribe("viewport-changed", (data, source) => {
    if (source === "main") updateViewport(data);
  });

  GraphObserver.subscribe("node-selected", ({ id }, source) => {
    if (source === "bird") return;

    birdG.selectAll(".node-group .node-shape")
      .attr("fill", d => d.id === id ? "#f7a44f" : null);
  });

  GraphObserver.subscribe("node-drag-end", () => {
    bounds = updateBounds();
  });

  document.getElementById("toggleConsole")?.addEventListener("click", () => {

    setTimeout(() => {

      const transform = d3.zoomTransform(document.getElementById("d3-svg"));

      updateViewport({
        transform,
        mainWidth: graphArea.clientWidth,
        mainHeight: graphArea.clientHeight
      });

    }, 320);
  });
});