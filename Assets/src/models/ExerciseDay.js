import {SdcModel, SdcQuerySet} from 'sdc_client';

export default class ExerciseDay extends SdcModel {


  static fields = {
      "day_plan": {
        "type": "ForeignKey",
        "required": false,
        "max_length": null,
        "is_relation": true,
        "many_to_many": false,
        "one_to_many": true,
        "many_to_one": false,
        "one_to_one": false,
        "related_model": "ExercisePlan",
        "remote_field": "plan",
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
      "user": {
        "type": "ForeignKey",
        "required": true,
        "max_length": null,
        "is_relation": true,
        "many_to_many": false,
        "one_to_many": false,
        "many_to_one": true,
        "one_to_one": false,
        "related_model": "SdcUser",
        "remote_field": "exerciseday",
        "reverse_relation": false
      },
      "days": {
        "type": "IntegerField",
        "required": true,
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
      "planed_date": {
        "type": "DateField",
        "required": true,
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
      "climbing_exercise": {
        "type": "ForeignKey",
        "required": false,
        "max_length": null,
        "is_relation": true,
        "many_to_many": false,
        "one_to_many": false,
        "many_to_one": true,
        "one_to_one": false,
        "related_model": "ClimbingExercises",
        "remote_field": "exerciseday",
        "reverse_relation": false
      }
    }

  constructor(data = {}) {
    super("ExerciseDay");
    this._toManyFields = [];
    this._day_plan = new SdcQuerySet('ExercisePlan', { plan: this.id });
    this._toManyFields.push([this._day_plan, 'plan']);
    this._id = null;
    this._user = new SdcQuerySet('SdcUser');
    this._days = null;
    this._planed_date = null;
    this._start_time = null;
    this._climbing_exercise = new SdcQuerySet('ClimbingExercises');
    this.setValues(data || {});
  }

  setValues(data = {}) {
    data.id ??= data.pk ?? null;
    try {
    this.day_plan.setFilter({ plan:  data.id });
    this.day_plan = data.day_plan || [];
    } catch {} 
    try {
      this.id = data.id ?? null;
    } catch {} 
    try {
      if (data.user) { this.user = data.user; }
    } catch {} 
    try {
      this.days = data.days ?? null;
    } catch {} 
    try {
      this.planed_date = data.planed_date ?? null;
    } catch {} 
    try {
      this.start_time = data.start_time ?? null;
    } catch {} 
    try {
      if (data.climbing_exercise) { this.climbing_exercise = data.climbing_exercise; }
    } catch {} 
  }

  set day_plan(value){
    this.setday_plan(value);
    this._updateForm('day_plan');
  }

  set id(value){
    this.setid(value);
    this._updateForm('id');
  }

  set user(value){
    this.setuser(value);
    this._updateForm('user');
  }

  set days(value){
    this.setdays(value);
    this._updateForm('days');
  }

  set planed_date(value){
    this.setplaned_date(value);
    this._updateForm('planed_date');
  }

  set start_time(value){
    this.setstart_time(value);
    this._updateForm('start_time');
  }

  set climbing_exercise(value){
    this.setclimbing_exercise(value);
    this._updateForm('climbing_exercise');
  }


  setday_plan(value){
    this.validate(value, ExerciseDay.fields.day_plan);
    this._day_plan.setIds(this.parseValue(value, ExerciseDay.fields.day_plan));
  }

  setid(value){
    this.validate(value, ExerciseDay.fields.id);
    this._toManyFields.forEach(([x, fn]) => x.setFilter({[fn]: value}));
    this._id = this.parseValue(value, ExerciseDay.fields.id);
  }

  setuser(value){
    this.validate(value, ExerciseDay.fields.user);
    this._user.setIds(this.parseValue(value, ExerciseDay.fields.user));
  }

  setdays(value){
    this.validate(value, ExerciseDay.fields.days);
    this._days = this.parseValue(value, ExerciseDay.fields.days);
  }

  setplaned_date(value){
    this.validate(value, ExerciseDay.fields.planed_date);
    this._planed_date = this.parseValue(value, ExerciseDay.fields.planed_date);
  }

  setstart_time(value){
    this.validate(value, ExerciseDay.fields.start_time);
    this._start_time = this.parseValue(value, ExerciseDay.fields.start_time);
  }

  setclimbing_exercise(value){
    this.validate(value, ExerciseDay.fields.climbing_exercise);
    this._climbing_exercise.setIds(this.parseValue(value, ExerciseDay.fields.climbing_exercise));
  }


  get day_plan(){
    return this._day_plan;
  }

  get id(){
    return this._id;
  }

  get user(){
    return this._user.length > 0 ? this._user[0] : this._user.new();
  }

  get days(){
    return this._days;
  }

  get planed_date(){
    return this._planed_date;
  }

  get start_time(){
    return this._start_time;
  }

  get climbing_exercise(){
    return this._climbing_exercise.length > 0 ? this._climbing_exercise[0] : this._climbing_exercise.new();
  }

}