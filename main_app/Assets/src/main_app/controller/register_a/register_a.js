import {AbstractSDC, app} from 'sdc_client';


class RegisterAController extends AbstractSDC {

    constructor() {
        super();
        this.contentUrl = "/sdc_view/main_app/register_a"; //<register-a></register-a>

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

    submitModelForm($form, e) {
        const isNew = this.type === 'create';
        const username = $form.find('[name=email]').val();
        const password = $form.find('[name=password1]').val();
        return this.defaultSubmitModelForm($form, e).then(() => {
            if (isNew) {
                return this.parentController.login(username, password);
            }
            return this.parentController.registrationDone(this, true);
        }).catch(() => {
            // The form already shows the errors.
        });
    }

}

app.register(RegisterAController).addMixin('sdc-model-form');