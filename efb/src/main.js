// SPDX-License-Identifier: GPL-3.0-or-later
// Registers the app with the MSFS 2024 EFB (official API: @microsoft/msfs-efb-api).
import { App, AppBootMode, AppSuspendMode, AppView, Efb } from "@microsoft/msfs-efb-api";
import { FSComponent } from "@microsoft/msfs-sdk";
import { Page } from "./page.js";

const BASE = "coui://html_ui/efb_ui/efb_apps/OilSpill727";

class OilSpill727View extends AppView {
  constructor(props) { super(props); this.host = FSComponent.createRef(); }
  render() { return FSComponent.buildComponent("div", { class: "oilspill727", ref: this.host }); }
  onAfterRender(node) {
    super.onAfterRender(node);
    this.page = new Page(this.host.instance);
    this.page.start();
  }
  onOpen() { super.onOpen(); this.page && this.page.start(); }
  onResume() { super.onResume(); this.page && this.page.start(); }
  onUpdate(time) { super.onUpdate(time); this.page && this.page.draw(false); }
  destroy() { this.page && this.page.destroy(); super.destroy(); }
}

class OilSpill727 extends App {
  constructor() {
    super();
    this.BootMode = AppBootMode.COLD;
    this.SuspendMode = AppSuspendMode.SLEEP; // stays loaded: the passes flown are kept when another app is open
  }
  get name() { return "Oil Spill 727"; }
  get internalName() { return "OilSpill727"; }
  get icon() { return `${BASE}/Assets/app-icon.svg`; }
  async install() { await Efb.loadCss(`${BASE}/OilSpill727.css`); }
  render() { return FSComponent.buildComponent(OilSpill727View, { bus: this.bus }); }
}

// The EFB hands over its bus on its own time, and use() throws until then: try again for a while.
(function register(n) {
  try { Efb.use(OilSpill727); } catch (e) {
    if (n < 60) setTimeout(() => register(n + 1), 500);
    else console.error("OilSpill727: not registered in the EFB", e);
  }
})(0);
