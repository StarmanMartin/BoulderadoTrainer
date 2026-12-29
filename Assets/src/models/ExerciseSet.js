import {SdcModel, SdcQuerySet} from 'sdc_client';

export default class ExerciseSet extends SdcModel {


  static fields = {
      "exercises": {
        "type": "ForeignKey",
        "required": false,
        "max_length": null,
        "is_relation": true,
        "many_to_many": false,
        "one_to_many": true,
        "many_to_one": false,
        "one_to_one": false,
        "related_model": "ExerciseElement",
        "remote_field": "exerciseSet",
        "reverse_relation": true
      },
      "id": {
        "type": "BigAutoField",
        "required": false,
        "max_length": null,
        "is_relation": false,
        "many_to_many": null,
        "one_to_many": null,
        "many_to_one": null,
        "one_to_one": null,
        "related_model": null,
        "remote_field": null,
        "reverse_relation": false
      },
      "start_time": {
        "type": "DateTimeField",
        "required": false,
        "max_length": null,
        "is_relation": false,
        "many_to_many": null,
        "one_to_many": null,
        "many_to_one": null,
        "one_to_one": null,
        "related_model": null,
        "remote_field": null,
        "reverse_relation": false
      },
      "set_type": {
        "type": "CharField",
        "required": true,
        "max_length": 5,
        "is_relation": false,
        "many_to_many": null,
        "one_to_many": null,
        "many_to_one": null,
        "one_to_one": null,
        "related_model": null,
        "remote_field": null,
        "reverse_relation": false
      },
      "day": {
        "type": "ForeignKey",
        "required": true,
        "max_length": null,
        "is_relation": true,
        "many_to_many": false,
        "one_to_many": false,
        "many_to_one": true,
        "one_to_one": false,
        "related_model": "ExercisePlan",
        "remote_field": "exerciseset",
        "reverse_relation": false
      },
      "pattern": {
        "type": "ForeignKey",
        "required": true,
        "max_length": null,
        "is_relation": true,
        "many_to_many": false,
        "one_to_many": false,
        "many_to_one": true,
        "one_to_one": false,
        "related_model": "WorkoutPattern",
        "remote_field": "exerciseset",
        "reverse_relation": false
      }
    }

  constructor(data = {}) {
    super("ExerciseSet");
    this._toManyFields = [];
    this._exercises = new SdcQuerySet('ExerciseElement', { exerciseSet: this.id });
    this._toManyFields.push([this._exercises, 'exerciseSet']);
    this._id = null;
    this._start_time = null;
    this._set_type = null;
    this._day = new SdcQuerySet('ExercisePlan');
    this._pattern = new SdcQuerySet('WorkoutPattern');
    this.setValues(data || {});
  }

  setValues(data = {}) {
    data.id ??= data.pk ?? null;
    try {
    this.exercises.setFilter({ exerciseSet:  data.id });
    this.exercises = data.exercises || [];
    } catch {} 
    try {
      this.id = data.id ?? null;
    } catch {} 
    try {
      this.start_time = data.start_time ?? null;
    } catch {} 
    try {
      this.set_type = data.set_type ?? null;
    } catch {} 
    try {
      if (data.day) { this.day = data.day; }
    } catch {} 
    try {
      if (data.pattern) { this.pattern = data.pattern; }
    } catch {} 
  }

  set exercises(value){
    this.setexercises(value);
    this._updateForm('exercises');
  }

  set id(value){
    this.setid(value);
    this._updateForm('id');
  }

  set start_time(value){
    this.setstart_time(value);
    this._updateForm('start_time');
  }

  set set_type(value){
    this.setset_type(value);
    this._updateForm('set_type');
  }

  set day(value){
    this.setday(value);
    this._updateForm('day');
  }

  set pattern(value){
    this.setpattern(value);
    this._updateForm('pattern');
  }


  setexercises(value){
    this.validate(value, ExerciseSet.fields.exercises);
    this._exercises.setIds(this.parseValue(value, ExerciseSet.fields.exercises));
  }

  setid(value){
    this.validate(value, ExerciseSet.fields.id);
    this._toManyFields.forEach(([x, fn]) => x.setFilter({[fn]: value}));
    this._id = this.parseValue(value, ExerciseSet.fields.id);
  }

  setstart_time(value){
    this.validate(value, ExerciseSet.fields.start_time);
    this._start_time = this.parseValue(value, ExerciseSet.fields.start_time);
  }

  setset_type(value){
    this.validate(value, ExerciseSet.fields.set_type);
    this._set_type = this.parseValue(value, ExerciseSet.fields.set_type);
  }

  setday(value){
    this.validate(value, ExerciseSet.fields.day);
    this._day.setIds(this.parseValue(value, ExerciseSet.fields.day));
  }

  setpattern(value){
    this.validate(value, ExerciseSet.fields.pattern);
    this._pattern.setIds(this.parseValue(value, ExerciseSet.fields.pattern));
  }


  get exercises(){
    return this._exercises;
  }

  get id(){
    return this._id;
  }

  get start_time(){
    return this._start_time;
  }

  get set_type(){
    return this._set_type;
  }

  get day(){
    return this._day.length > 0 ? this._day[0] : this._day.new();
  }

  get pattern(){
    return this._pattern.length > 0 ? this._pattern[0] : this._pattern.new();
  }

}