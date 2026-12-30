import {AbstractSDC, app, trigger} from 'sdc_client';


class RegisterController extends AbstractSDC {
  static registration_process = ['register-a', 'register-b', 'register-c'];

  constructor() {
    super();
    this.contentUrl = "/sdc_view/main_app/register"; //<register></register>
    this._state = 0;
    this._maxState = 0;
    this._model = this.querySet('SdcUser');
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
  // - onLoad (DOM not set)                          //
  // - willShow  (DOM set)                           //
  // - onRefresh  (recalled on reload)              //
  //-------------------------------------------------//
  // - onRemove                                      //
  //-------------------------------------------------//


  onLoad($html) {
    const user = sdcUser.user;
    if (user) {
      // The account exists (see login()): go on with the training data.
      this._model = this.querySet('SdcUser', {id: user.id});
      this._done[0] = true;
      this._state = this._maxState = 1;
      $html.filter('.sdc_detail_view').add($html.find('.sdc_detail_view'))
        .attr('data-default-controller', 'register-b?model=model');
    }
    return super.onLoad($html);
  }

  /**
   * Logs the new user in. The other steps edit the user's own data, which needs a login. The page is loaded again,
   * because the open sockets and the CSRF token still belong to the anonymous visitor.
   */
  login(username, password) {
    const data = {
      _method: 'api',
      csrfmiddlewaretoken: window.CSRF_TOKEN,
      username,
      password,
      next: '/~register'
    };
    return app.post(this, '/sdc_view/sdc_user/sdc_login', data)
      .then(() => location.assign('/~register'), () => location.assign('/~sdc-login'));
  }

  willShow() {
    return super.willShow();
  }

  onRefresh(controller) {
    this.check(controller);
    return super.onRefresh();
  }

  check(controller) {
    let regIdx = RegisterController.registration_process.indexOf(controller._tagName);
    if (regIdx >= 0) {
      if (regIdx > 0 && !this._done[regIdx - 1]) {
        const firstOpen = this._done.indexOf(false);
        this._maxState = firstOpen;
        this._gotToNext(firstOpen);
        return false;
      }
      this._state = regIdx;
      this._maxState = Math.max(this._state, this._maxState);
    }
    return true;
  }

  register_state() {
    switch (this._maxState) {
      case 0:
        return <div className="state-bar">
          <a className="navigation-links" href="/*/register-a?model=model">{gettext('1) Account')}</a>
          <span>{gettext('2) Training')}</span>
          <span>{gettext('3) Final')}</span>
        </div>
      case 1:
        return <div className="state-bar">
          <a className="navigation-links" href="/*/register-a?model=model">{gettext('1) Account')}</a>
          <a className="navigation-links" href="/*/register-b?model=model">{gettext('2) Training')}</a>
          <span>{gettext('3) Final')}</span>
        </div>
      case 2:
        return <div className="state-bar">
          <a className="navigation-links" href="/*/register-a?model=model">{gettext('1) Account')}</a>
          <a className="navigation-links" href="/*/register-b?model=model">{gettext('2) Training')}</a>
          <a className="navigation-links" href="/*/register-c?model=model">{gettext('3) Final')}</a>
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
    this._state = idx;
    this._maxState = Math.max(idx, this._maxState);
    setTimeout(()=> {
      trigger('goTo', `/*/${RegisterController.registration_process[this._state]}?model=model`);
    }, 10);
    this.refresh();

  }

  get model() {
    return this._model;
  }
}

app.register(RegisterController, true);