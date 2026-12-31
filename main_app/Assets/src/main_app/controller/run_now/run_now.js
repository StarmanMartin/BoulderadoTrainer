import {AbstractSDC, app, trigger} from 'sdc_client';


/**
 * Dialog to set up a workout for right now, independent of the week plan. Opened by "Run now" in `<calender-view>`.
 *
 * - Intensity (1 to 10), focus (arms, legs or core) and type (0 endurance to 10 maximum strength). It suggests the level
 *   of the user's grade and the focus that is next.
 * - The workout is added to today in the calendar; the planned workout of today stays.
 * - Requires a login.
 */
class RunNowController extends AbstractSDC {

  constructor() {
    super();
    this.contentUrl = "/sdc_view/main_app/run_now"; //<run-now></run-now>
    // The suggested values change with the settings and the last workout.
    this.contentReload = true;
    this.events.unshift({
      input: {
        '.form-range': ($range) => $range.closest('div').find('output').text($range.val()),
      },
    });
  }

  /**
   * Creates the workout and starts it at once. An unfinished spontaneous workout of today is replaced.
   */
  startWorkout($btn) {
    const $status = this.find('.run-now-status').text('');
    const args = {
      intensity: parseInt(this.find('[name=intensity]').val()),
      strain: this.find('[name=strain]:checked').val(),
      ratio: parseInt(this.find('[name=ratio]').val()),
    };
    $btn.prop('disabled', true);
    return this.serverCall('create_workout', args).then(({workout}) => {
      const $modal = this.find('.modal');
      $modal.one('hidden.bs.modal', () => trigger('goTo', `/*/run-workout?workout=${workout}`));
      Modal.getOrCreateInstance($modal[0]).hide();
    }, () => {
      $status.text(gettext('The workout could not be created.'));
    }).then(() => $btn.prop('disabled', false));
  }

}

app.register(RunNowController, false);
