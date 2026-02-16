import {AbstractSDC, app} from 'sdc_client';


class RunWorkoutController extends AbstractSDC {

  constructor() {
    super();
    this.contentUrl = "/sdc_view/main_app/run_workout/%(workout)s"; //<run-workout data-workout=""></run-workout>
    this._isLoaded = false;
    this._clountdownDone = false;
    this._setCounter = 0;
    this._repCounter = 0;
    this._exCounter = 0;
    this._$currentSetContainer = null;
    this._$currentRepContainer = null;
    this._$exContainer =  null;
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

  onInit(workout) {
    this.model = this.newModel('ExercisePlan', {pk: workout});
    this.$workoutContent = this.model.detailView(-1, () => {
      this._isLoaded = true;
      this.refresh();
    });
  }

  onLoad($html) {
    return super.onLoad($html);
  }

  willShow() {
    this.startWorkout();
    return super.willShow();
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
      this._exCounter = 0;
    }
    this._$currentRepContainer.find(`.exercise-meta-container.active`).removeClass('active');
    this._$exContainer = this._$currentRepContainer.find(`.exercise-meta-container-${this._exCounter}`);
    if(!this._$exContainer || this._$exContainer.length === 0) {
      this._$currentRepContainer = null;
      return this.nextExercise();
    }
    this._$exContainer.addClass('active');
    this._exCounter++;
    const {pk} = this._$exContainer.data();
    this._$currentSetContainer.find('.exercise-container.active').removeClass('active');
    this._$currentSetContainer.find(`.exercise-container-${pk}`).addClass('active');
    this._$exContainer.find('.btn-control').hide();
    setTimeout(()=> {
      this._$exContainer.find('.btn-control').fadeIn(200);
    }, 500);

  }

  startWorkout() {
    let $span = this.find('.text-count-down');
    let val = 1;
    $span.text(val);
    let countDown = () => {
      setTimeout(() => {
        val -= 1;
        $span.text(val);
        if (val === -1) {
          this._$currentSetContainer.find('.set-title').hide();
          this._repCounter = 0;
          this._exCounter = 0;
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
      setTimeout(()=> {
        amount--;
        if(amount === 0) {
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
RunWorkoutController.prototype._on_init_params = function() {return ["workout"]; };