import {AbstractSDC, app} from 'sdc_client';

class SettingsEditorController extends AbstractSDC {

    constructor() {
        super();
        this.contentUrl = "/sdc_view/main_app/settings_editor"; //<settings-editor></settings-editor>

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
        const user_id = sdcUser.user.values.pk;
        this.model = this.newModel('UserSettings', {user_id});
        this.type = 'edit';
        this.form_generator = () => this.model.editForm(-1, this._onFormLoaded.bind(this));
        this.isAutoChange = true;
        return super.onLoad($html);
    }

    willShow() {
        return super.willShow();
    }

    onRefresh() {
        return super.onRefresh();
    }

}

app.register(SettingsEditorController, false).addMixin("sdc-model-form");