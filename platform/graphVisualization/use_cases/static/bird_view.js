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

  const birdContainer = document.querySelector(".bird-view");

  function getNodeId(n) {
    if (!n) return null;
    return typeof n === "object" ? n.id : n;
  }

  const posById = Object.fromEntries(mainData.nodes.map(n => [n.id, n]));

  function syncPositions() {
    birdG.selectAll(".node-group")
      .attr("transform", d => {
        const p = posById[d.id];
        return p ? `translate(${p.x},${p.y})` : null;
      });

    birdG.selectAll("line")
      .attr("x1", d => posById[getNodeId(d.source)]?.x)
      .attr("y1", d => posById[getNodeId(d.source)]?.y)
      .attr("x2", d => posById[getNodeId(d.target)]?.x)
      .attr("y2", d => posById[getNodeId(d.target)]?.y);
  }

  syncPositions();

  const xs = mainData.nodes.map(n => n.x);
  const ys = mainData.nodes.map(n => n.y);

  const padding = 40;
  const minX = Math.min(...xs) - padding;
  const minY = Math.min(...ys) - padding;
  const maxX = Math.max(...xs) + padding;
  const maxY = Math.max(...ys) + padding;

  const graphW = maxX - minX;
  const graphH = maxY - minY;

  birdSvgEl.setAttribute("viewBox", `${minX} ${minY} ${graphW} ${graphH}`);
  birdSvgEl.setAttribute("preserveAspectRatio", "xMidYMid meet");

  const birdW = birdContainer.clientWidth || 240;
  const birdH = birdContainer.clientHeight || 150;
  const birdScale = Math.min(birdW / graphW, birdH / graphH);

  birdSvg.selectAll(".bird-viewport").remove();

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

    const clampedX = Math.max(minX, rectX);
    const clampedY = Math.max(minY, rectY);

    const clampedRight = Math.min(maxX, rectX + w);
    const clampedBottom = Math.min(maxY, rectY + h);

    viewport
      .attr("x", clampedX)
      .attr("y", clampedY)
      .attr("width", Math.max(0, clampedRight - clampedX))
      .attr("height", Math.max(0, clampedBottom - clampedY));
  }

  mainData.simulation.on("tick.bird", syncPositions);

  const graphArea = document.querySelector(".graph-area");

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
    birdG.selectAll(".node-group circle")
        .attr("fill", d => d.id === id ? "#f7a44f" : "#4f8ef7");
    birdG.selectAll(".node-group rect:first-child")
        .attr("fill", d => d.id === id ? "#f7a44f" : "#4f8ef7");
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