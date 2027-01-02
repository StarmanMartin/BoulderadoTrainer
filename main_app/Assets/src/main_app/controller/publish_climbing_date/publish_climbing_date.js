import {AbstractSDC, app} from 'sdc_client';


/**
 * Dialog to publish a `ClimbingDate`: gym, date and time, what is planned, grades and children. Opened by "Publish date"
 * in `<calender-view>`. Opened by a button with `data-climbing-date`, it edits this date instead.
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
    this.find('.modal').on('show.bs.modal', (e) => this.loadForm(e.relatedTarget?.dataset.climbingDate))
      // All models share the form of the dialog: live updates of an old one would write into it.
      .on('hidden.bs.modal', () => this._closeModel());
    return super.willShow();
  }

  onRemove() {
    this._closeModel();
    return super.onRemove();
  }

  _closeModel() {
    this._climbingDates?.close();
    this._climbingDates = null;
  }

  loadForm(pk) {
    this._closeModel();
    this.find('.only-publish').toggle(!pk);
    this.find('.only-edit').toggle(!!pk);
    const query = pk ? {id: parseInt(pk)} : {};
    this._climbingDates = this.querySet('ClimbingDate', query);
    const model = this._climbingDates.new(query);
    // No live updates: when somebody joins, they would replace what the publisher has typed.
    model.setValues = () => null;
    const $btn = this.find('[type=submit]').prop('disabled', true);
    const $form = model.form({
      cbResolve: () => {
        $btn.prop('disabled', false);
        this.refresh();
      }
    }).addClass('container-fluid');
    this.find('.form-container').empty().append($form);
  }

  submitModelForm($form, e) {
    const $btn = $form.find('[type=submit]').prop('disabled', true);
    return this.defaultSubmitModelForm($form, e).then(() => {
      Modal.getOrCreateInstance(this.find('.modal')[0]).hide();
    }).catch((answer) => {
      // The form already shows the errors. Without a form, the date is gone; SDC has shown the message.
      if (!answer?.html) {
        Modal.getOrCreateInstance(this.find('.modal')[0]).hide();
      }
    }).then(() => $btn.prop('disabled', false));
  }

}

app.register(PublishClimbingDateController, false);
