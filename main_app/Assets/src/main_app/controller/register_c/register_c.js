import {AbstractSDC, app, trigger} from 'sdc_client';


class RegisterCController extends AbstractSDC {

    constructor() {
        super();
        this.contentUrl = "/sdc_view/main_app/register_c"; //<register-c></register-c>
        // The summary shows the settings of step b, so load it again instead of re-showing the old one.
        this.navReuse = false;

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
        this.parentController.check(this);
        return super.onLoad($html);
    }

    willShow() {
        return super.willShow();
    }

    onRefresh() {
        return super.onRefresh();
    }

    confirm() {
        this.model.is_confirmed = true;
        this.model.save();
        trigger('goTo', ['', 'welcome-view']);
    }

}

app.register(RegisterCController).addMixin('sdc-detail-view');