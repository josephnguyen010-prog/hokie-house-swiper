// The Map page: campus and every mapped Complex, coloured by Commute.
// Choosing a place (on the map or in the list) draws a line to campus with the distance.
// Without this script, or without the map tiles, the list beside it still works.
(function () {
  "use strict";
  var box = document.getElementById("map");
  var dataEl = document.getElementById("map-data");
  if (!box || !dataEl || !window.L) return;
  var data = JSON.parse(dataEl.textContent);
  var campus = [data.campus.lat, data.campus.lng];

  var map = L.map(box, { scrollWheelZoom: false, zoomControl: true }).setView(campus, 14);
  L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
    maxZoom: 19,
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
  }).addTo(map);

  var COLOURS = { "Walk to campus": "#2f7a45", "Bus route": "#1f5fae", "Car needed": "#b26a12" };

  L.circleMarker(campus, { radius: 11, color: "#ffffff", weight: 3, fillColor: "#861f41", fillOpacity: 1 })
    .addTo(map)
    .bindTooltip("Campus: " + data.campus.name, { permanent: true, direction: "top", offset: [0, -10], className: "campus-label" });

  var line = null;
  var markers = {};
  var links = {};
  Array.prototype.forEach.call(document.querySelectorAll(".near-list a[data-id]"), function (a) {
    links[a.getAttribute("data-id")] = a;
  });

  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; });
  }

  function choose(p, pan) {
    if (line) map.removeLayer(line);
    line = L.polyline([campus, [p.lat, p.lng]], { color: "#861f41", weight: 3, dashArray: "6 8", opacity: 0.9 }).addTo(map);
    markers[p.id].openPopup();
    if (pan) map.fitBounds(line.getBounds(), { padding: [60, 60], maxZoom: 16 });
    Object.keys(links).forEach(function (id) {
      if (String(id) === String(p.id)) links[id].setAttribute("aria-current", "true");
      else links[id].removeAttribute("aria-current");
    });
  }

  var bounds = L.latLngBounds([campus]);
  data.points.forEach(function (p) {
    var m = L.circleMarker([p.lat, p.lng], {
      radius: 8, color: "#ffffff", weight: 2, fillColor: COLOURS[p.commute] || "#555", fillOpacity: 1
    }).addTo(map);
    m.bindPopup(
      '<strong class="pop-name">' + esc(p.name) + "</strong>" +
      '<span class="pop-miles">' + p.miles.toFixed(1) + " mi to campus</span>" +
      '<span class="pop-meta">' + esc(p.type) + " · " + esc(p.commute) + "</span>" +
      '<span class="pop-meta">' + p.plans + " plan" + (p.plans === 1 ? "" : "s") + (p.from ? " from " + esc(p.from) : "") + "</span>" +
      '<span class="pop-links"><a class="pop-link" href="' + esc(p.url) + '">See plans</a>' +
      '<a class="pop-link" href="' + esc(p.directions) + '" target="_blank" rel="noopener">Directions</a></span>'
    );
    m.on("click", function () { choose(p, false); });
    markers[p.id] = m;
    bounds.extend([p.lat, p.lng]);
    var link = links[p.id];
    if (link) {
      link.addEventListener("click", function (e) {
        if (e.metaKey || e.ctrlKey || e.shiftKey) return;
        e.preventDefault();
        choose(p, true);
        box.scrollIntoView({ block: "nearest", behavior: "smooth" });
      });
    }
  });

  map.fitBounds(bounds, { padding: [30, 30] });
  var focus = data.points.filter(function (p) { return p.id === data.focus; })[0];
  if (focus) choose(focus, true);
})();
