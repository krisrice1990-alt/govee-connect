// Govee Connect dashboard card.
//
// Registered by editor.py: the frontend/ directory is served from
// /govee_connect_static and this module is added with
// frontend.add_extra_js_url during integration setup, so the card
// appears in the dashboard card picker (window.customCards below).
// It is a plain entity card: it shows one configured entity (a Govee
// light/switch/plug outlet, or any switch/light) and toggles it.
// Designs: "simple" (name + state + toggle) and "compact" (one line).
// No account, no network calls beyond Home Assistant's own hass API.

const CARD_ELEMENT = "govee-connect-card";
const CARD_EDITOR_ELEMENT = "govee-connect-card-editor";
const DESIGNS = ["simple", "compact"];

class GoveeConnectCard extends HTMLElement {
  static getConfigElement() {
    return document.createElement(CARD_EDITOR_ELEMENT);
  }

  static getStubConfig(hass) {
    const states = hass?.states ?? {};
    const entity =
      Object.keys(states).find(
        (id) =>
          (id.startsWith("switch.") || id.startsWith("light.")) &&
          /govee/i.test(states[id]?.attributes?.friendly_name ?? ""),
      ) ??
      Object.keys(states).find(
        (id) => id.startsWith("switch.") || id.startsWith("light."),
      ) ??
      "";
    return { entity, design: "simple" };
  }

  setConfig(config) {
    if (!config || typeof config !== "object") {
      throw new Error("Govee Connect card: config is required");
    }
    const design = DESIGNS.includes(config.design) ? config.design : "simple";
    this._config = { ...config, design };
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    this._render();
  }

  getCardSize() {
    return this._config?.design === "compact" ? 1 : 2;
  }

  _toggle() {
    const entityId = this._config?.entity;
    if (!this._hass || !entityId) return;
    const domain = entityId.split(".")[0];
    if (domain !== "switch" && domain !== "light") return;
    this._hass.callService(domain, "toggle", { entity_id: entityId });
  }

  _render() {
    if (!this._config) return;
    const entityId = this._config.entity ?? "";
    const stateObj = entityId ? this._hass?.states?.[entityId] : undefined;
    const name =
      this._config.name ??
      stateObj?.attributes?.friendly_name ??
      entityId ??
      "Govee Connect";
    const state = stateObj ? stateObj.state : "unavailable";
    const compact = this._config.design === "compact";
    const toggleable =
      entityId.startsWith("switch.") || entityId.startsWith("light.");

    if (!this.shadowRoot) this.attachShadow({ mode: "open" });
    this.shadowRoot.innerHTML = `
      <style>
        ha-card { padding: ${compact ? "8px 16px" : "16px"}; }
        .row { display: flex; align-items: center; gap: 12px; }
        .name { flex: 1; font-weight: 500; overflow: hidden;
                text-overflow: ellipsis; white-space: nowrap; }
        .state { color: var(--secondary-text-color); text-transform: capitalize; }
        button { min-height: 40px; padding: 0 16px; border: 0; border-radius: 4px;
                 background: var(--primary-color); color: var(--text-primary-color, #fff);
                 cursor: pointer; font: inherit; }
        button[disabled] { opacity: 0.5; cursor: default; }
        .hint { color: var(--secondary-text-color); font-size: 0.9em; }
      </style>
      <ha-card>
        <div class="row">
          <div class="name"></div>
          <div class="state"></div>
          ${toggleable ? `<button type="button">Toggle</button>` : ""}
        </div>
        ${compact ? "" : `<div class="hint"></div>`}
      </ha-card>`;
    this.shadowRoot.querySelector(".name").textContent = name;
    this.shadowRoot.querySelector(".state").textContent = state;
    const hint = this.shadowRoot.querySelector(".hint");
    if (hint) {
      hint.textContent = entityId
        ? entityId
        : "Pick an entity in the card editor.";
    }
    const button = this.shadowRoot.querySelector("button");
    if (button) {
      button.disabled = !stateObj;
      button.addEventListener("click", () => this._toggle());
    }
  }
}

class GoveeConnectCardEditor extends HTMLElement {
  setConfig(config) {
    this._config = { design: "simple", ...config };
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
  }

  _changed(patch) {
    this._config = { ...this._config, ...patch };
    this.dispatchEvent(
      new CustomEvent("config-changed", {
        detail: { config: this._config },
        bubbles: true,
        composed: true,
      }),
    );
  }

  _render() {
    if (!this.shadowRoot) this.attachShadow({ mode: "open" });
    this.shadowRoot.innerHTML = `
      <style>
        label { display: block; margin: 12px 0 4px; font-weight: 500; }
        input, select { width: 100%; box-sizing: border-box; min-height: 40px;
                        padding: 0 8px; font: inherit; }
      </style>
      <label for="entity">Entity</label>
      <input id="entity" type="text" placeholder="switch.govee_h5080_outlet_1" />
      <label for="design">Design</label>
      <select id="design">
        <option value="simple">Simple</option>
        <option value="compact">Compact</option>
      </select>`;
    const entity = this.shadowRoot.querySelector("#entity");
    entity.value = this._config?.entity ?? "";
    entity.addEventListener("change", () =>
      this._changed({ entity: entity.value.trim() }),
    );
    const design = this.shadowRoot.querySelector("#design");
    design.value = DESIGNS.includes(this._config?.design)
      ? this._config.design
      : "simple";
    design.addEventListener("change", () =>
      this._changed({ design: design.value }),
    );
  }
}

if (!customElements.get(CARD_ELEMENT)) {
  customElements.define(CARD_ELEMENT, GoveeConnectCard);
}
if (!customElements.get(CARD_EDITOR_ELEMENT)) {
  customElements.define(CARD_EDITOR_ELEMENT, GoveeConnectCardEditor);
}

window.customCards = window.customCards || [];
if (!window.customCards.some((card) => card.type === CARD_ELEMENT)) {
  window.customCards.push({
    type: CARD_ELEMENT,
    name: "Govee Connect",
    description:
      "Show and toggle a Govee light, switch or plug outlet. Simple or compact design.",
    preview: true,
  });
}
