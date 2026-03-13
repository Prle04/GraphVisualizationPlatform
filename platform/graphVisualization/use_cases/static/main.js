window.addEventListener("graph-ready", function (event) {
  const { svgId } = event.detail;

  if (svgId === "d3-svg") {
    const mainSvg = d3.select("#d3-svg");
    const mainG = mainSvg.select("g");

    const zoom = d3.zoom()
      .scaleExtent([0.05, 10])
      .on("zoom", (event) => {
        mainG.attr("transform", event.transform);

        const graphAreaEl = document.querySelector(".graph-area");
        const liveMainWidth = graphAreaEl.clientWidth;
        const liveMainHeight = graphAreaEl.clientHeight;

        GraphObserver.publish("viewport-changed", {
          transform: event.transform,
          mainWidth: liveMainWidth,
          mainHeight: liveMainHeight,
        }, "main");
      });
    mainSvg.call(zoom);

    const mainSim = window.__graphData["d3-svg"].simulation;
    mainG.selectAll(".node-group").call(
      d3.drag()
        .on("start", (event, d) => {
          if (!event.active) mainSim.alphaTarget(0.3).restart();
          d.fx = d.x; d.fy = d.y;
        })
        .on("drag", (event, d) => {
          d.fx = event.x; d.fy = event.y;
          GraphObserver.publish("node-dragged", { id: d.id, x: d.x, y: d.y }, "main");
        })
        .on("end", (event, d) => {
          if (!event.active) mainSim.alphaTarget(0);
          d.fx = null; d.fy = null;
          GraphObserver.publish("node-drag-end", { id: d.id }, "main");
        })
    );

    mainG.selectAll(".node-group").on("click", (event, d) => {
      event.stopPropagation();
      mainG.selectAll(".node-shape").attr("fill", null).attr("class", "node-shape");

      d3.select(event.currentTarget).select(".node-shape").attr("fill", "#f7a44f");

      const graphAreaEl = document.querySelector(".graph-area");
      const mainWidth = graphAreaEl.clientWidth;
      const mainHeight = graphAreaEl.clientHeight;

      const scale = 1.5;
      const tx = mainWidth / 2 - d.x * scale;
      const ty = mainHeight / 2 - d.y * scale;

      mainSvg.transition().duration(500).call(zoom.transform,
        d3.zoomIdentity.translate(tx, ty).scale(scale)
      );

      GraphObserver.publish("node-selected", { id: d.id }, "main");
    });

    mainG.selectAll(".node-group .node-shape")
      .on("mouseover", (event, d) => {
        const datum = d || d3.select(event.currentTarget.closest(".node-group")).datum();
        const entries = Object.entries(datum)
          .filter(([k]) => !["x","y","vx","vy","fx","fy","index"].includes(k))
          .map(([k, v]) => `<b>${k}</b>: ${v}`).join("<br>");
        d3.select("#platform-tooltip").html(entries).style("opacity", 1);
      })
      .on("mousemove", (event) => {
        d3.select("#platform-tooltip")
          .style("left", (event.pageX + 14) + "px")
          .style("top", (event.pageY - 10) + "px");
      })
      .on("mouseout", () => d3.select("#platform-tooltip").style("opacity", 0));

    GraphObserver.subscribe("node-selected", ({ id }, source) => {
      if (source === "main") return;
      mainG.selectAll(".node-shape")
        .attr("fill", d => d.id === id ? "#f7a44f" : null);
    });

    mainSvg.on("click", () => {
      mainG.selectAll(".node-shape")
        .attr("fill", null).attr("class", "node-shape");
      GraphObserver.publish("node-selected", { id: null }, "main");
    });
  }
});