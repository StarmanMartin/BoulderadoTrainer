import {AbstractSDC, app} from 'sdc_client';


/**
 * Dialog to publish a `ClimbingDate`: gym, date and time, what is planned, grades and children. Opened by "Publish date"
 * in `<calender-view>`.
 *
 * - The user can choose the main gym and the gyms selected in the settings. Grades are suggested from the settings.
 * - Everyone with this gym sees the date in the calendar at once.
 * - Requires a login.
 */
class PublishClimbingDateController extends AbstractSDC {

  constructor() {
    super();
    this.contentUrl = "/sdc_view/main_app/publish_climbing_date"; //<publish-climbing-date></publish-climbing-date>
  }

  willShow() {
    // A new form each time: gyms and grades may have changed in the settings.
    this.find('.modal').on('show.bs.modal', () => this.loadForm());
    return super.willShow();
  }

  loadForm() {
    const model = this.querySet('ClimbingDate').new();
    const $form = model.form({cbResolve: () => this.refresh()}).addClass('container-fluid');
    this.find('.form-container').empty().append($form);
  }

  submitModelForm($form, e) {
    const $btn = $form.find('[type=submit]').prop('disabled', true);
    return this.defaultSubmitModelForm($form, e).then(() => {
      Modal.getOrCreateInstance(this.find('.modal')[0]).hide();
    }).catch(() => {
      // The form already shows the errors.
    }).then(() => $btn.prop('disabled', false));
  }

}

app.register(PublishClimbingDateController, false);
