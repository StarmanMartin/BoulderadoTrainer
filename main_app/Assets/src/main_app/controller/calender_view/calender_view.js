import {AbstractSDC, app} from 'sdc_client';

function textToColor(word) {
  let a = 0;
  for (let char of word) {
    a += char.charCodeAt(0);
  }

  a = a ** 3;
  let b = 50 + (a % 206);
  a = 50 + Math.floor(a / 206);
  let c = 50 + (a % 206);
  a = 50 + (Math.floor(a / 206) % 206);

  return `rgb(${a},${b},${c})`;
}


class CalenderViewController extends AbstractSDC {

    constructor() {
        super();
        this.contentUrl = "/sdc_view/main_app/calender_view"; //<calender-view></calender-view>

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
        return super.onLoad($html);
    }

    willShow() {
      this.find('.div-calender-marker').each(function() {
        $(this).css('backgroundColor', textToColor(this.text.trim()));
      });
        return super.willShow();
    }

    onRefresh() {
        return super.onRefresh();
    }
}

app.register(CalenderViewController);