(function () {
  "use strict";

  var state = null;
  var view = "info";
  var retreatId = null;
  var busy = false;
  var stamp = Date.now();

  var login = document.getElementById("login");
  var app = document.getElementById("app");
  var panel = document.getElementById("panel");
  var statusEl = document.getElementById("status");
  var nav = document.getElementById("nav");

  function esc(value) {
    return String(value == null ? "" : value).replace(/[&<>"']/g, function (ch) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch];
    });
  }

  function status(message, isError) {
    statusEl.textContent = message || "";
    statusEl.classList.toggle("error", !!isError);
  }

  async function api(method, path, body) {
    var opts = { method: method, credentials: "same-origin", headers: {} };
    if (body instanceof FormData) {
      opts.body = body;
    } else if (body != null) {
      opts.headers["Content-Type"] = "application/json";
      opts.body = JSON.stringify(body);
    }
    var res = await fetch(path, opts);
    var data = await res.json().catch(function () { return {}; });
    if (res.status === 401) {
      showLogin();
      throw new Error(data.error || "Please sign in.");
    }
    if (!res.ok) throw new Error(data.error || "Something went wrong.");
    return data;
  }

  function showLogin() {
    app.hidden = true;
    login.hidden = false;
  }

  function showApp() {
    login.hidden = true;
    app.hidden = false;
  }

  async function loadSite() {
    state = await api("GET", "/api/site");
    if (!state.retreats.some(function (retreat) { return retreat.id === retreatId; })) {
      retreatId = state.retreats.length ? state.retreats[0].id : null;
    }
    showApp();
    render();
  }

  function render() {
    Array.prototype.forEach.call(nav.querySelectorAll("button"), function (button) {
      if (button.dataset.view === view) button.setAttribute("aria-current", "page");
      else button.removeAttribute("aria-current");
    });
    if (view === "info") panel.innerHTML = renderInfo();
    else if (view === "offers") panel.innerHTML = renderOffers();
    else if (view === "retreats") panel.innerHTML = renderRetreats();
    else if (view === "photos") panel.innerHTML = renderPhotos();
    else panel.innerHTML = renderPassword();
  }

  function renderInfo() {
    var groups = [];
    state.fields.forEach(function (field) {
      var group = groups.find(function (item) { return item.name === field.group; });
      if (!group) groups.push(group = { name: field.group, fields: [] });
      group.fields.push(field);
    });
    var html = '<h2 class="page-title">Information</h2><p class="lede">These are the words on the home page, about page, retreats, upcoming dates and contact page. Saving updates the website files.</p><form id="copy-form">';
    groups.forEach(function (group) {
      html += '<fieldset><legend>' + esc(group.name) + "</legend>";
      group.fields.forEach(function (field) {
        var value = state.copy[field.id] || "";
        var id = "f-" + field.id;
        html += '<div class="stack"><label for="' + esc(id) + '">' + esc(field.label) + "</label>";
        if (field.type === "line") {
          html += '<input id="' + esc(id) + '" name="' + esc(field.id) + '" maxlength="' + field.max + '" value="' + esc(value) + '">';
        } else {
          html += '<textarea id="' + esc(id) + '" name="' + esc(field.id) + '" maxlength="' + field.max + '" rows="' + (field.rows || 4) + '">' + esc(value) + "</textarea>";
        }
        if (field.hint) html += '<p class="hint">' + esc(field.hint) + "</p>";
        html += "</div>";
      });
      html += "</fieldset>";
    });
    html += '<button class="primary" type="submit">Save information</button></form>';
    return html;
  }

  function renderOffers() {
    var html = '<h2 class="page-title">Offers</h2><p class="lede">A date, a price, or a special place. It shows on Upcoming Retreats and on the home page only when “Show on the website” is on.</p>';
    html += '<form id="new-offer" class="card"><h3>New offer</h3>' + offerFields("", false) + '<button class="primary" type="submit">Add offer</button></form>';
    if (!state.offers.length) html += '<p class="empty">No offers yet.</p>';
    state.offers.forEach(function (offer) {
      html += '<form class="card" data-offer="' + esc(offer.id) + '"><div class="card-top"><h3>' + esc(offer.title) + "</h3>";
      html += '<span class="badge ' + (offer.live ? "live" : "wait") + '">' + (offer.live ? "On the website" : "Draft") + "</span></div>";
      html += offerFields(offer, true);
      html += '<div class="actions"><button class="primary" type="submit">Save offer</button>';
      html += '<button class="quiet" type="button" data-action="move-offer" data-id="' + esc(offer.id) + '" data-dir="-1">Up</button>';
      html += '<button class="quiet" type="button" data-action="move-offer" data-id="' + esc(offer.id) + '" data-dir="1">Down</button>';
      html += '<button class="danger" type="button" data-action="delete-offer" data-id="' + esc(offer.id) + '">Delete</button></div></form>';
    });
    return html;
  }

  function offerFields(offer, named) {
    var title = named ? offer.title : "";
    var place = named ? offer.place : "";
    var dates = named ? offer.dates : "";
    var price = named ? offer.price : "";
    var detail = named ? offer.detail : "";
    var live = named && offer.live;
    return '<div class="stack"><label>Title</label><input name="title" required maxlength="120" value="' + esc(title) + '"></div>' +
      '<div class="stack"><label>Place</label><input name="place" maxlength="80" value="' + esc(place) + '"></div>' +
      '<div class="stack"><label>Dates</label><input name="dates" maxlength="80" value="' + esc(dates) + '"></div>' +
      '<div class="stack"><label>Price or offer</label><input name="price" maxlength="40" value="' + esc(price) + '" placeholder="Early place €890"></div>' +
      '<div class="stack"><label>Details</label><textarea name="detail" maxlength="2000" rows="4">' + esc(detail) + "</textarea></div>" +
      '<label class="check"><input type="checkbox" name="live"' + (live ? " checked" : "") + "> Show on the website</label>";
  }

  function renderRetreats() {
    var html = '<h2 class="page-title">Previous retreats</h2>';
    html += '<p class="lede">Upload photos here. They stay off the website until you convert them to WebP and publish. Only those WebP photos appear on the Previous Retreats page.</p>';
    html += '<p class="actions"><a href="/previous-retreats.html" target="_blank" rel="noopener">Open the Previous Retreats page</a></p>';
    html += '<form id="new-retreat" class="inline"><input name="title" maxlength="160" placeholder="Retreat name" required><button class="primary" type="submit">Add retreat</button></form>';
    html += '<div class="retreats"><div class="retreat-list">';
    state.retreats.forEach(function (retreat) {
      var live = retreat.photos.filter(function (photo) { return photo.published; }).length;
      var waiting = retreat.photos.length - live;
      html += '<button type="button" data-action="select-retreat" data-id="' + esc(retreat.id) + '"' + (retreat.id === retreatId ? ' aria-current="true"' : "") + ">";
      html += "<strong>" + esc(retreat.title) + "</strong><br><span class=\"meta\">" + live + " live · " + waiting + " waiting</span></button>";
    });
    html += "</div><div>";
    var retreat = state.retreats.find(function (item) { return item.id === retreatId; });
    if (!retreat) {
      html += '<p class="empty">Add a retreat to start a gallery.</p></div></div>';
      return html;
    }
    html += '<form id="retreat-title" class="inline" data-id="' + esc(retreat.id) + '"><input name="title" maxlength="160" value="' + esc(retreat.title) + '" required><button class="primary" type="submit">Save name</button></form>';
    html += '<div class="actions" style="margin:12px 0"><button class="quiet" type="button" data-action="move-retreat" data-id="' + esc(retreat.id) + '" data-dir="-1">Move up</button>';
    html += '<button class="quiet" type="button" data-action="move-retreat" data-id="' + esc(retreat.id) + '" data-dir="1">Move down</button>';
    html += '<button class="danger" type="button" data-action="delete-retreat" data-id="' + esc(retreat.id) + '">Delete retreat</button></div>';
    html += '<form id="upload-photos" data-id="' + esc(retreat.id) + '"><div class="stack"><label for="photo-files">Add photos</label><input id="photo-files" name="file" type="file" accept="image/jpeg,image/png,image/webp,image/gif" multiple required></div>';
    html += '<div class="actions"><button class="primary" type="submit">Upload</button>';
    if (retreat.photos.some(function (photo) { return !photo.published; })) {
      html += '<button class="quiet" type="button" data-action="publish-all" data-id="' + esc(retreat.id) + '">Publish all as WebP</button>';
    }
    html += "</div></form>";
    if (!retreat.photos.length) html += '<p class="empty">No photos for this retreat yet.</p>';
    html += '<div class="photo-grid">';
    retreat.photos.forEach(function (photo) {
      html += '<article class="photo-card"><img src="' + esc(photo.preview) + "?t=" + stamp + '" alt="">';
      html += '<p>' + (photo.published ? '<span class="badge live">Live as WebP</span>' : '<span class="badge wait">Not on the website</span>') + "</p>";
      html += '<form data-action="save-alt" data-retreat="' + esc(retreat.id) + '" data-id="' + esc(photo.id) + '"><label>Caption</label><input name="alt" maxlength="180" value="' + esc(photo.alt) + '"><button class="quiet" type="submit">Save caption</button></form>';
      html += '<div class="actions">';
      if (photo.published) {
        html += '<button class="quiet" type="button" data-action="unpublish-photo" data-retreat="' + esc(retreat.id) + '" data-id="' + esc(photo.id) + '">Take off the website</button>';
      } else {
        html += '<button class="primary" type="button" data-action="publish-photo" data-retreat="' + esc(retreat.id) + '" data-id="' + esc(photo.id) + '">Convert to WebP and publish</button>';
      }
      html += '<button class="danger" type="button" data-action="delete-photo" data-retreat="' + esc(retreat.id) + '" data-id="' + esc(photo.id) + '">Delete</button></div></article>';
    });
    html += "</div></div></div>";
    return html;
  }

  function renderPhotos() {
    var html = '<h2 class="page-title">Photos</h2><p class="lede">These pictures are already on the site. Replacing one updates that page immediately. Previous retreat galleries are separate: those photos are published only as WebP.</p>';
    var groups = [];
    state.photos.forEach(function (photo) {
      var group = groups.find(function (item) { return item.name === photo.group; });
      if (!group) groups.push(group = { name: photo.group, items: [] });
      group.items.push(photo);
    });
    groups.forEach(function (group) {
      html += '<h3 class="group-title">' + esc(group.name) + '</h3><div class="shot-grid">';
      group.items.forEach(function (photo) {
        html += '<form class="shot" data-photo="' + esc(photo.id) + '"><img src="/' + esc(photo.file) + "?t=" + stamp + '" alt=""><h3>' + esc(photo.label) + "</h3>";
        html += '<input type="file" name="file" accept="image/jpeg,image/png,image/webp,image/gif" required>';
        html += '<div class="actions"><button class="primary" type="submit">Replace</button></div></form>';
      });
      html += "</div>";
    });
    return html;
  }

  function renderPassword() {
    return '<h2 class="page-title">Password</h2><p class="lede">On the live site, set this password as the Cloudflare secret ADMIN_PASSWORD. This form changes the password only for the local owner panel on this computer.</p>' +
      '<form id="password-form" class="card"><div class="stack"><label>Current password</label><input name="current" type="password" autocomplete="current-password" required></div>' +
      '<div class="stack"><label>New password</label><input name="next" type="password" autocomplete="new-password" minlength="8" required></div>' +
      '<button class="primary" type="submit">Change password</button></form>';
  }

  function offerPayload(form) {
    return {
      title: form.elements.title.value,
      place: form.elements.place.value,
      dates: form.elements.dates.value,
      price: form.elements.price.value,
      detail: form.elements.detail.value,
      live: form.elements.live.checked
    };
  }

  async function run(button, work) {
    if (busy) return;
    busy = true;
    if (button) button.disabled = true;
    try {
      await work();
    } catch (error) {
      status(error.message || "Something went wrong.", true);
    } finally {
      busy = false;
      if (button && button.isConnected) button.disabled = false;
    }
  }

  document.getElementById("login-form").addEventListener("submit", function (event) {
    event.preventDefault();
    var error = document.getElementById("login-error");
    error.textContent = "";
    run(event.submitter, async function () {
      var res = await fetch("/api/login", {
        method: "POST",
        credentials: "same-origin",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ password: document.getElementById("password").value })
      });
      var data = await res.json().catch(function () { return {}; });
      if (!res.ok) {
        error.textContent = data.error || "Could not sign in.";
        return;
      }
      document.getElementById("password").value = "";
      await loadSite();
      status("");
    });
  });

  document.getElementById("logout").addEventListener("click", function () {
    run(null, async function () {
      await api("POST", "/api/logout");
      state = null;
      showLogin();
    });
  });

  nav.addEventListener("click", function (event) {
    var button = event.target.closest("[data-view]");
    if (!button) return;
    view = button.dataset.view;
    status("");
    render();
  });

  panel.addEventListener("submit", function (event) {
    var form = event.target;
    if (!(form instanceof HTMLFormElement)) return;
    event.preventDefault();
    run(event.submitter, async function () {
      if (form.id === "copy-form") {
        var copy = {};
        state.fields.forEach(function (field) { copy[field.id] = form.elements[field.id].value; });
        state = await api("PUT", "/api/copy", copy);
        status("Saved. The website is updated.");
        render();
        return;
      }
      if (form.id === "new-offer") {
        state = await api("POST", "/api/offers", offerPayload(form));
        status("Offer added.");
        render();
        return;
      }
      if (form.dataset.offer) {
        state = await api("PUT", "/api/offers/" + form.dataset.offer, offerPayload(form));
        status("Offer saved.");
        render();
        return;
      }
      if (form.id === "new-retreat") {
        state = await api("POST", "/api/retreats", { title: form.elements.title.value });
        retreatId = state.retreats[0] ? state.retreats[0].id : null;
        status("Retreat added. Upload photos, then publish them as WebP.");
        render();
        return;
      }
      if (form.id === "retreat-title") {
        state = await api("PUT", "/api/retreats/" + form.dataset.id, { title: form.elements.title.value });
        status("Name saved on the Previous Retreats page.");
        render();
        return;
      }
      if (form.id === "upload-photos") {
        var files = Array.prototype.slice.call(form.elements.file.files);
        for (var i = 0; i < files.length; i++) {
          status("Uploading " + (i + 1) + " of " + files.length + ". Not on the website yet.");
          var body = new FormData();
          body.append("file", files[i]);
          state = await api("POST", "/api/retreats/" + form.dataset.id + "/photos", body);
        }
        stamp = Date.now();
        status("Uploaded. They stay private until you publish them as WebP.");
        render();
        return;
      }
      if (form.dataset.action === "save-alt") {
        state = await api("PUT", "/api/retreats/" + form.dataset.retreat + "/photos/" + form.dataset.id, { alt: form.elements.alt.value });
        status("Caption saved.");
        render();
        return;
      }
      if (form.dataset.photo) {
        var photoBody = new FormData();
        photoBody.append("file", form.elements.file.files[0]);
        state = await api("POST", "/api/photos/" + form.dataset.photo, photoBody);
        stamp = Date.now();
        status("Photo replaced on the website.");
        render();
        return;
      }
      if (form.id === "password-form") {
        await api("POST", "/api/password", { current: form.elements.current.value, next: form.elements.next.value });
        form.reset();
        status("Password changed.");
      }
    });
  });

  panel.addEventListener("click", function (event) {
    var button = event.target.closest("[data-action]");
    if (!button) return;
    var action = button.dataset.action;
    run(button, async function () {
      if (action === "select-retreat") {
        retreatId = button.dataset.id;
        status("");
        render();
        return;
      }
      if (action === "move-offer") {
        state = await api("POST", "/api/offers/" + button.dataset.id + "/move", { direction: Number(button.dataset.dir) });
        render();
        return;
      }
      if (action === "delete-offer") {
        if (!confirm("Delete this offer?")) return;
        state = await api("DELETE", "/api/offers/" + button.dataset.id);
        status("Offer deleted.");
        render();
        return;
      }
      if (action === "move-retreat") {
        state = await api("POST", "/api/retreats/" + button.dataset.id + "/move", { direction: Number(button.dataset.dir) });
        render();
        return;
      }
      if (action === "delete-retreat") {
        if (!confirm("Delete this retreat and its photos from the website?")) return;
        state = await api("DELETE", "/api/retreats/" + button.dataset.id);
        retreatId = state.retreats[0] ? state.retreats[0].id : null;
        status("Retreat deleted.");
        render();
        return;
      }
      if (action === "publish-photo" || action === "unpublish-photo" || action === "delete-photo" || action === "publish-all") {
        var retreat = button.dataset.retreat || button.dataset.id;
        var photo = button.dataset.id;
        if (action === "publish-all") {
          state = await api("POST", "/api/retreats/" + retreat + "/publish-all");
          status("Draft photos are now WebP images on Previous Retreats.");
        } else if (action === "publish-photo") {
          var alt = button.closest(".photo-card").querySelector("[name=alt]").value;
          state = await api("POST", "/api/retreats/" + retreat + "/photos/" + photo + "/publish", { alt: alt });
          status("Published. The photo is now a WebP image on Previous Retreats.");
        } else if (action === "unpublish-photo") {
          state = await api("POST", "/api/retreats/" + retreat + "/photos/" + photo + "/unpublish");
          status("Removed from the website. The original is still here.");
        } else {
          if (!confirm("Delete this photo?")) return;
          state = await api("DELETE", "/api/retreats/" + retreat + "/photos/" + photo);
          status("Photo deleted.");
        }
        stamp = Date.now();
        render();
      }
    });
  });

  api("GET", "/api/me").then(loadSite).catch(function () { showLogin(); });
})();
