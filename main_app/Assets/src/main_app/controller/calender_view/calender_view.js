import { AbstractSDC, app, trigger } from 'sdc_client';
import { textToColor, scrollToX } from '../utils/html_stylings.js';


class CalenderViewController extends AbstractSDC {

  constructor() {
    super();
    this.contentUrl = "/sdc_view/main_app/calender_view"; //<calender-view></calender-view>
    this.model = null;
    this._isFirst = true;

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
     * Uncomment the following line to add events;is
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
    this.model = sdcUser.user.settings;
    return super.onLoad($html);
  }


  on_update() {
    this.find('.div-calender-marker').each(function () {
      let $this = $(this);
      $this.css('backgroundColor', textToColor($this.text().trim()));
    });
    if (this._isFirst && this.find('.calender-super-container').length) {
      this._isFirst = false;
      scrollToX(this.find('.calender-super-container'), this.find('.is-today'));
    }


  }

  willShow() {
    // Drop the shown day with the modal: saving the settings deletes all planned days, so a day kept here
    // would be requested again although it no longer exists.
    this.$container.on('hidden.bs.modal', () => {
      this._openPk = null;
      this.refresh();
    });
    return super.willShow();
  }

  onRefresh() {
    this.on_update();
    return super.onRefresh();
  }

  open_modal($btn) {
    this._openPk = $btn.data('instance-pk');
    this.refresh();
  }

  modal_content() {
    if(Number.isFinite(this._openPk)) {
      return <exercise-day-overview data-pk={this._openPk}></exercise-day-overview>;
    }
    return <div></div>;
  }
}

app.register(CalenderViewController).addMixin('sdc-detail-view');