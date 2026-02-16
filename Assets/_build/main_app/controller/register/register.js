import {AbstractSDC, app, trigger} from 'sdc_client';


class RegisterController extends AbstractSDC {
  static registration_process = ['register-a', 'register-b', 'register-c'];

  constructor() {
    super();
    this.contentUrl = "/sdc_view/main_app/register"; //<register></register>
    this._state = 0;
    this._maxState = 0;
    this._model = this.newModel('SdcUser');
    this._modelSettings = null;
    this._done = [false, false, false];

    /**
     * Uncomment the following line to make sure the HTML template
     * of this controller is not cached and reloaded for every instance
     * of this controller.
     */
    // this.contentReload = true;

    /**
     * Uncomment the following line to make this controller asynchronous.
     * This means that the parent controller finishes loading without
     * waiting for this controller
     */
    // this.load_async = true;

    /**
     * Events is an array of dom events.
     * The pattern is {'event': {'dom_selector': handler}}
     * Uncomment the following line to add events;
     */
    // this.events.unshift({'click': {'.header-sample': (ev, $elem)=> $elem.css('border', '2px solid black')}});
  }

  //-------------------------------------------------//
  // Lifecycle handler                               //
  // - onInit (tag parameter)                        //
  // - onLoad (DOM not set)                          //
  // - willShow  (DOM set)                           //
  // - onRefresh  (recalled on reload)              //
  //-------------------------------------------------//
  // - onRemove                                      //
  //-------------------------------------------------//

  onInit() {
  }

  onLoad($html) {
    return super.onLoad($html);
  }

  willShow() {
    return super.willShow();
  }

  onRefresh(contoller) {
    let regIdx = RegisterController.registration_process.indexOf(contoller._tagName);
    if (regIdx >= 0) {
      if (regIdx > 0 && !this._done[regIdx - 1]) {
        regIdx = this._maxState = 0;
        this._gotToNext(0);
      }
      this._state = regIdx;
      this._maxState = Math.max(this._state, this._maxState);
    }

    return super.onRefresh();
  }

  register_state() {
    switch (this._maxState) {
      case 0:
        return <div className="state-bar">
          <a className="navigation-links" href="/*/register-a?model=model">1) Account</a>
          <span>2) Training</span>
          <span>3) Final</span>
        </div>
      case 1:
        return <div className="state-bar">
          <a className="navigation-links" href="/*/register-a?model=model">1) Account</a>
          <a className="navigation-links" href="/*/register-b?model=model">2) Training</a>
          <span>3) Final</span>
        </div>
      case 2:
        return <div className="state-bar">
          <a className="navigation-links" href="/*/register-a?model=model">1) Account</a>
          <a className="navigation-links" href="/*/register-b?model=model">2) Training</a>
          <a className="navigation-links" href="/*/register-c?model=model">3) Final</a>
        </div>
    }
  }

  async registrationDone(controller, isDone) {
    const idx = RegisterController.registration_process.indexOf(controller._tagName);
    if (this._done[idx] !== isDone) {
      this._done[idx] = isDone;
      if (isDone) {
        this._gotToNext(idx + 1);
      }
    }
  }

  async _gotToNext(idx) {
    if (idx === 1) {
      await this.getUserSettings();
    }
    this._state = idx;
    this._maxState = Math.max(idx, this._maxState);
    trigger('goTo', `/*/${RegisterController.registration_process[this._state]}?model=model`);
    this.refresh();

  }

  async getUserSettings() {
    if (!this._modelSettings) {
      this._modelSettings = this.newModel('UserSettings', {user_id: this._model.values.pk});
      await this._modelSettings.load();
    }

    return this._modelSettings;

  }

  get model() {
    let idx = Math.max(RegisterController.registration_process.indexOf(this.navControllerPath.at(-1)), 0);
    while (idx > 0 && !this._done[idx - 1]) {
      idx--
    }
    if (idx === 0 || idx === 2) {
      return this._model;
    } else {
      return this._modelSettings;

    }
  }
}

app.register(RegisterController, true);