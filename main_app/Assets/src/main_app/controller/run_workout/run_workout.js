import {AbstractSDC, app, trigger} from 'sdc_client';


class RunWorkoutController extends AbstractSDC {

  constructor() {
    super();
    this.contentUrl = "/sdc_view/main_app/run_workout/%(workout)s"; //<run-workout data-workout=""></run-workout>
    // The navigator must not show a previous run again: a workout starts from the beginning, or with the parameter
    // resume where the user stopped.
    this.navReuse = false;
    this._clountdownDone = false;
    this._setCounter = 0;
    this._repCounter = 0;
    this._exCounter = 0;
    // Where the first set starts; only changed to resume a workout.
    this._firstRep = 0;
    this._firstEx = 0;
    this._$currentSetContainer = null;
    this._$currentRepContainer = null;
    this._$exContainer =  null;
    this._timers = new Set();
    this._wasShown = false;
    this._startedAt = null;
    this._duration = 0;
    this._rating = null;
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
    return super.onLoad($html);
  }

  willShow() {
    if (this.find('.workout-missing').length > 0) {
      return super.willShow();
    }
    this._startedAt = Date.now();
    if (this.params.resume) {
      this.resumeWorkout();
    } else {
      this.startWorkout();
    }
    return super.willShow();
  }

  /** Starts with the first exercise that was not done yet. Without saved progress that is the very first one. */
  resumeWorkout() {
    const start = ({position, duration} = {}) => {
      if (this._isLeft()) {
        return;
      }
      const $exercise = this.find('.exercise-meta-container').eq(position || 0);
      if (position > 0 && $exercise.length > 0) {
        const $round = $exercise.parent();
        const $set = $round.parent();
        this._startedAt = Date.now() - duration * 1000;
        this._setCounter = this.find('.workout-container').index($set);
        this._firstRep = $set.find('.exercise-rep-meta-container').index($round);
        this._firstEx = $exercise.index();
      }
      this.startWorkout();
    };
    return this.serverCall('load_progress', {plan_id: parseInt(this.params.workout)}).then(start, () => start());
  }

  /** The position is the number of exercises done. If it cannot be saved, the workout just goes on. */
  saveProgress() {
    const position = this.find('.exercise-meta-container').index(this._$exContainer);
    if (position > 0) {
      const duration = Math.round((Date.now() - this._startedAt) / 1000);
      const args = {plan_id: parseInt(this.params.workout), position, duration};
      this.serverCall('save_progress', args).then(() => {}, () => {});
    }
  }

  onRemove() {
    this._timers.forEach((timer) => clearTimeout(timer));
    this._timers.clear();
    return super.onRemove();
  }

  /** Like setTimeout, but the workout stops when the user leaves this view. */
  _later(callback, ms) {
    const timer = setTimeout(() => {
      this._timers.delete(timer);
      if (!this._isLeft()) {
        callback();
      }
    }, ms);
    this._timers.add(timer);
  }

  /** The navigator keeps a view for a while after the user left it, without the class 'active'. */
  _isLeft() {
    const isHidden = this.$container.parents('.sdc_sub_detail_container').not('.active').length > 0;
    this._wasShown ||= !isHidden;
    return isHidden && this._wasShown;
  }

  finishWorkout() {
    this.find('.workout-container, .div-count-down-container').removeClass('active');
    this.find('.workout-finished').addClass('active');
    if (this._setCounter > 0) {
      this._duration = Math.round((Date.now() - this._startedAt) / 1000);
      this.saveWorkout();
    }
  }

  /** Saved at once, so that the workout also counts without a rating; a rating saves it again. */
  saveWorkout() {
    const $status = this.find('.save-status').text(gettext('Saving...'));
    const $retry = this.find('.btn-save-again').hide();
    const args = {plan_id: parseInt(this.params.workout), duration: this._duration, rating: this._rating};
    return this.serverCall('save_workout', args).then((result) => {
      let text = gettext('Your workout is saved.');
      if (result?.rounds_change > 0) {
        text += ' ' + gettext('Your next workouts get more rounds.');
      } else if (result?.rounds_change < 0) {
        text += ' ' + gettext('Your next workouts get fewer rounds.');
      }
      $status.text(text);
    }, () => {
      $status.text(gettext('Your workout could not be saved.'));
      $retry.show();
    });
  }

  rateWorkout($btn) {
    this._rating = parseInt($btn.data('rating'));
    this.find('.btn-rating').removeClass('active').attr('aria-pressed', 'false');
    $btn.addClass('active').attr('aria-pressed', 'true');
    return this.saveWorkout();
  }

  closeWorkout() {
    trigger('goTo', '/~main-view');
  }

  nextExercise() {
    if (!this._$currentRepContainer) {
      this._$currentSetContainer.find(`.exercise-rep-meta-container`).removeClass('active');
      this._$currentRepContainer = this._$currentSetContainer.find(`.exercise-rep-meta-container-${this._repCounter}`);
      if (!this._$currentRepContainer || this._$currentRepContainer.length === 0) {
        this._setCounter++;
        return this.startWorkout();
      }
      this._$currentRepContainer.addClass('active');
      this._repCounter++;
      this._exCounter = this._firstEx;
      this._firstEx = 0;
    }
    this._$currentRepContainer.find(`.exercise-meta-container.active`).removeClass('active');
    this._$exContainer = this._$currentRepContainer.find(`.exercise-meta-container-${this._exCounter}`);
    if(!this._$exContainer || this._$exContainer.length === 0) {
      this._$currentRepContainer = null;
      return this.nextExercise();
    }
    this._$exContainer.addClass('active');
    this._exCounter++;
    this.saveProgress();
    const {pk} = this._$exContainer.data();
    this._$currentSetContainer.find('.exercise-container.active').removeClass('active');
    this._$currentSetContainer.find(`.exercise-container-${pk}`).addClass('active');
    this._$exContainer.find('.btn-control').hide();
    this._later(()=> {
      this._$exContainer.find('.btn-control').fadeIn(200);
    }, 500);

  }

  startWorkout() {
    if (this.find(`.workout-container-${this._setCounter}`).length === 0) {
      return this.finishWorkout();
    }
    let $span = this.find('.text-count-down');
    let val = 1;
    $span.text(val);
    let countDown = () => {
      this._later(() => {
        val -= 1;
        $span.text(val);
        if (val === -1) {
          this._$currentSetContainer.find('.set-title').hide();
          this._repCounter = this._firstRep;
          this._firstRep = 0;
          this.nextExercise();
        } else {
          if (val === 0) {
            this._clountdownDone = true;
            this._$currentSetContainer = this.find(`.workout-container-${this._setCounter}`);
            this._$currentSetContainer.addClass('active').find('.set-title').show();
            this.find('.div-count-down-container').removeClass('active');
            this._currentExercise = -1;
          }
          countDown();
        }

      }, 1000);
    };

    this.find('.workout-container').removeClass('active');
    this.find('.div-count-down-container').addClass('active');

    countDown();

  }

  startTimer($btn) {
    let {amount} = this._$exContainer.data();
    $btn.hide();
    const $amountSpan = this._$exContainer.find('.amount .value');
    const nextStep = ()=> {
      this._later(()=> {
        amount--;
        if(amount <= 0) {
          this.nextExercise();
          return;
        }
        $amountSpan.text(amount);
        nextStep();
      }, 1000);
    };
    nextStep();

  }

  onRefresh() {
    return super.onRefresh();
  }

}

app.register(RunWorkoutController, false);