import { AbstractSDC, app, trigger } from 'sdc_client';


class RegisterBController extends AbstractSDC {

  constructor() {
    super();
    this.contentUrl = "/sdc_view/main_app/register_b"; //<register-b></register-b>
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



  async onLoad($html) {
    if ( this.parentController.check(this)) {
      this.model = await this.params.model[0].settings.get();
    }

    return super.onLoad($html);
  }

  willShow() {
    return super.willShow();
  }

  onRefresh() {
    return super.onRefresh();
  }

  done_and_next() {
    this.parentController.registrationDone(this, true);
  }


}

app.register(RegisterBController).addMixin('sdc-model-form');