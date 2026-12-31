import {SdcModel, SdcQuerySet} from 'sdc_client';

export default class ExercisePlan extends SdcModel {


  static fields = {
      "logs": {
        "type": "ForeignKey",
        "required": false,
        "max_length": null,
        "is_relation": true,
        "many_to_many": false,
        "one_to_many": true,
        "many_to_one": false,
        "one_to_one": false,
        "related_model": "WorkoutLog",
        "remote_field": "plan",
        "reverse_relation": true
      },
      "progress": {
        "type": "ForeignKey",
        "required": false,
        "max_length": null,
        "is_relation": true,
        "many_to_many": false,
        "one_to_many": true,
        "many_to_one": false,
        "one_to_one": false,
        "related_model": "WorkoutProgress",
        "remote_field": "plan",
        "reverse_relation": true
      },
      "exerciseset_set": {
        "type": "ForeignKey",
        "required": false,
        "max_length": null,
        "is_relation": true,
        "many_to_many": false,
        "one_to_many": true,
        "many_to_one": false,
        "one_to_one": false,
        "related_model": "ExerciseSet",
        "remote_field": "day",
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
      "e_type": {
        "type": "CharField",
        "required": true,
        "max_length": 2,
        "is_relation": false,
        "many_to_many": null,
        "one_to_many": null,
        "many_to_one": null,
        "one_to_one": null,
        "related_model": null,
        "remote_field": null,
        "reverse_relation": false
      },
      "strain": {
        "type": "CharField",
        "required": true,
        "max_length": 2,
        "is_relation": false,
        "many_to_many": null,
        "one_to_many": null,
        "many_to_one": null,
        "one_to_one": null,
        "related_model": null,
        "remote_field": null,
        "reverse_relation": false
      },
      "workout_pattern": {
        "type": "CharField",
        "required": true,
        "max_length": 255,
        "is_relation": false,
        "many_to_many": null,
        "one_to_many": null,
        "many_to_one": null,
        "one_to_one": null,
        "related_model": null,
        "remote_field": null,
        "reverse_relation": false
      },
      "is_spontaneous": {
        "type": "BooleanField",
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
      "plan": {
        "type": "ForeignKey",
        "required": true,
        "max_length": null,
        "is_relation": true,
        "many_to_many": false,
        "one_to_many": false,
        "many_to_one": true,
        "one_to_one": false,
        "related_model": "ExerciseDay",
        "remote_field": "day_plan",
        "reverse_relation": false
      }
    }

  constructor(data = {}) {
    super("ExercisePlan");
    this._toManyFields = [];
    this._logs = new SdcQuerySet('WorkoutLog', { plan: this.id });
    this._toManyFields.push([this._logs, 'plan']);
    this._progress = new SdcQuerySet('WorkoutProgress', { plan: this.id });
    this._toManyFields.push([this._progress, 'plan']);
    this._exerciseset_set = new SdcQuerySet('ExerciseSet', { day: this.id });
    this._toManyFields.push([this._exerciseset_set, 'day']);
    this._id = null;
    this._e_type = null;
    this._strain = null;
    this._workout_pattern = null;
    this._is_spontaneous = null;
    this._plan = new SdcQuerySet('ExerciseDay');
    this.setValues(data || {});
  }

  setValues(data = {}) {
    data.id ??= data.pk ?? null;
    try {
    this.logs.setFilter({ plan:  data.id });
    this.logs = data.logs || [];
    } catch {} 
    try {
    this.progress.setFilter({ plan:  data.id });
    this.progress = data.progress || [];
    } catch {} 
    try {
    this.exerciseset_set.setFilter({ day:  data.id });
    this.exerciseset_set = data.exerciseset_set || [];
    } catch {} 
    try {
      this.id = data.id ?? null;
    } catch {} 
    try {
      this.e_type = data.e_type ?? null;
    } catch {} 
    try {
      this.strain = data.strain ?? null;
    } catch {} 
    try {
      this.workout_pattern = data.workout_pattern ?? null;
    } catch {} 
    try {
      this.is_spontaneous = data.is_spontaneous ?? null;
    } catch {} 
    try {
      if (data.plan) { this.plan = data.plan; }
    } catch {} 
  }

  set logs(value){
    this.setlogs(value);
    this._updateForm('logs');
  }

  set progress(value){
    this.setprogress(value);
    this._updateForm('progress');
  }

  set exerciseset_set(value){
    this.setexerciseset_set(value);
    this._updateForm('exerciseset_set');
  }

  set id(value){
    this.setid(value);
    this._updateForm('id');
  }

  set e_type(value){
    this.sete_type(value);
    this._updateForm('e_type');
  }

  set strain(value){
    this.setstrain(value);
    this._updateForm('strain');
  }

  set workout_pattern(value){
    this.setworkout_pattern(value);
    this._updateForm('workout_pattern');
  }

  set is_spontaneous(value){
    this.setis_spontaneous(value);
    this._updateForm('is_spontaneous');
  }

  set plan(value){
    this.setplan(value);
    this._updateForm('plan');
  }


  setlogs(value){
    this.validate(value, ExercisePlan.fields.logs);
    this._logs.setIds(this.parseValue(value, ExercisePlan.fields.logs));
  }

  setprogress(value){
    this.validate(value, ExercisePlan.fields.progress);
    this._progress.setIds(this.parseValue(value, ExercisePlan.fields.progress));
  }

  setexerciseset_set(value){
    this.validate(value, ExercisePlan.fields.exerciseset_set);
    this._exerciseset_set.setIds(this.parseValue(value, ExercisePlan.fields.exerciseset_set));
  }

  setid(value){
    this.validate(value, ExercisePlan.fields.id);
    this._toManyFields.forEach(([x, fn]) => x.setFilter({[fn]: value}));
    this._id = this.parseValue(value, ExercisePlan.fields.id);
  }

  sete_type(value){
    this.validate(value, ExercisePlan.fields.e_type);
    this._e_type = this.parseValue(value, ExercisePlan.fields.e_type);
  }

  setstrain(value){
    this.validate(value, ExercisePlan.fields.strain);
    this._strain = this.parseValue(value, ExercisePlan.fields.strain);
  }

  setworkout_pattern(value){
    this.validate(value, ExercisePlan.fields.workout_pattern);
    this._workout_pattern = this.parseValue(value, ExercisePlan.fields.workout_pattern);
  }

  setis_spontaneous(value){
    this.validate(value, ExercisePlan.fields.is_spontaneous);
    this._is_spontaneous = this.parseValue(value, ExercisePlan.fields.is_spontaneous);
  }

  setplan(value){
    this.validate(value, ExercisePlan.fields.plan);
    this._plan.setIds(this.parseValue(value, ExercisePlan.fields.plan));
  }


  get logs(){
    return this._logs;
  }

  get progress(){
    return this._progress;
  }

  get exerciseset_set(){
    return this._exerciseset_set;
  }

  get id(){
    return this._id;
  }

  get e_type(){
    return this._e_type;
  }

  get strain(){
    return this._strain;
  }

  get workout_pattern(){
    return this._workout_pattern;
  }

  get is_spontaneous(){
    return this._is_spontaneous;
  }

  get plan(){
    return this._plan.length > 0 ? this._plan[0] : this._plan.new();
  }

}