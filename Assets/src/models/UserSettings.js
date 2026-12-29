import {SdcModel, SdcQuerySet} from 'sdc_client';

export default class UserSettings extends SdcModel {


  static fields = {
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
        "type": "OneToOneField",
        "required": false,
        "max_length": null,
        "is_relation": true,
        "many_to_many": false,
        "one_to_many": false,
        "many_to_one": false,
        "one_to_one": true,
        "related_model": "SdcUser",
        "remote_field": "settings",
        "reverse_relation": false
      },
      "bouldering_grade": {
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
      "climbing_grade": {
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
      "monday": {
        "type": "CharField",
        "required": true,
        "max_length": 7,
        "is_relation": false,
        "many_to_many": null,
        "one_to_many": null,
        "many_to_one": null,
        "one_to_one": null,
        "related_model": null,
        "remote_field": null,
        "reverse_relation": false
      },
      "tuesday": {
        "type": "CharField",
        "required": true,
        "max_length": 7,
        "is_relation": false,
        "many_to_many": null,
        "one_to_many": null,
        "many_to_one": null,
        "one_to_one": null,
        "related_model": null,
        "remote_field": null,
        "reverse_relation": false
      },
      "wednesday": {
        "type": "CharField",
        "required": true,
        "max_length": 7,
        "is_relation": false,
        "many_to_many": null,
        "one_to_many": null,
        "many_to_one": null,
        "one_to_one": null,
        "related_model": null,
        "remote_field": null,
        "reverse_relation": false
      },
      "thursday": {
        "type": "CharField",
        "required": true,
        "max_length": 7,
        "is_relation": false,
        "many_to_many": null,
        "one_to_many": null,
        "many_to_one": null,
        "one_to_one": null,
        "related_model": null,
        "remote_field": null,
        "reverse_relation": false
      },
      "friday": {
        "type": "CharField",
        "required": true,
        "max_length": 7,
        "is_relation": false,
        "many_to_many": null,
        "one_to_many": null,
        "many_to_one": null,
        "one_to_one": null,
        "related_model": null,
        "remote_field": null,
        "reverse_relation": false
      },
      "saturday": {
        "type": "CharField",
        "required": true,
        "max_length": 7,
        "is_relation": false,
        "many_to_many": null,
        "one_to_many": null,
        "many_to_one": null,
        "one_to_one": null,
        "related_model": null,
        "remote_field": null,
        "reverse_relation": false
      },
      "sunday": {
        "type": "CharField",
        "required": true,
        "max_length": 7,
        "is_relation": false,
        "many_to_many": null,
        "one_to_many": null,
        "many_to_one": null,
        "one_to_one": null,
        "related_model": null,
        "remote_field": null,
        "reverse_relation": false
      },
      "workout_plan": {
        "type": "CharField",
        "required": false,
        "max_length": 7,
        "is_relation": false,
        "many_to_many": null,
        "one_to_many": null,
        "many_to_one": null,
        "one_to_one": null,
        "related_model": null,
        "remote_field": null,
        "reverse_relation": false
      },
      "workout_points": {
        "type": "IntegerField",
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
      "gyms": {
        "type": "ManyToManyField",
        "required": false,
        "max_length": null,
        "is_relation": true,
        "many_to_many": true,
        "one_to_many": false,
        "many_to_one": false,
        "one_to_one": false,
        "related_model": "Gym",
        "remote_field": "guests",
        "reverse_relation": false
      },
      "equipment": {
        "type": "ManyToManyField",
        "required": false,
        "max_length": null,
        "is_relation": true,
        "many_to_many": true,
        "one_to_many": false,
        "many_to_one": false,
        "one_to_one": false,
        "related_model": "SportsEquipment",
        "remote_field": "guests",
        "reverse_relation": false
      }
    }

  constructor(data = {}) {
    super("UserSettings");
    this._toManyFields = [];
    this._id = null;
    this._user = new SdcQuerySet('SdcUser');
    this._bouldering_grade = null;
    this._climbing_grade = null;
    this._monday = null;
    this._tuesday = null;
    this._wednesday = null;
    this._thursday = null;
    this._friday = null;
    this._saturday = null;
    this._sunday = null;
    this._workout_plan = null;
    this._workout_points = null;
    this._gyms = new SdcQuerySet('Gym');
    this._toManyFields.push([this._gyms, 'guests']);
    this._equipment = new SdcQuerySet('SportsEquipment');
    this._toManyFields.push([this._equipment, 'guests']);
    this.setValues(data || {});
  }

  setValues(data = {}) {
    data.id ??= data.pk ?? null;
    try {
      this.id = data.id ?? null;
    } catch {} 
    try {
      if (data.user) { this.user = data.user; }
    } catch {} 
    try {
      this.bouldering_grade = data.bouldering_grade ?? null;
    } catch {} 
    try {
      this.climbing_grade = data.climbing_grade ?? null;
    } catch {} 
    try {
      this.monday = data.monday ?? null;
    } catch {} 
    try {
      this.tuesday = data.tuesday ?? null;
    } catch {} 
    try {
      this.wednesday = data.wednesday ?? null;
    } catch {} 
    try {
      this.thursday = data.thursday ?? null;
    } catch {} 
    try {
      this.friday = data.friday ?? null;
    } catch {} 
    try {
      this.saturday = data.saturday ?? null;
    } catch {} 
    try {
      this.sunday = data.sunday ?? null;
    } catch {} 
    try {
      this.workout_plan = data.workout_plan ?? null;
    } catch {} 
    try {
      this.workout_points = data.workout_points ?? null;
    } catch {} 
    try {
    this.gyms.setFilter({ guests:  data.id });
    this.gyms = data.gyms || [];
    } catch {} 
    try {
    this.equipment.setFilter({ guests:  data.id });
    this.equipment = data.equipment || [];
    } catch {} 
  }

  set id(value){
    this.setid(value);
    this._updateForm('id');
  }

  set user(value){
    this.setuser(value);
    this._updateForm('user');
  }

  set bouldering_grade(value){
    this.setbouldering_grade(value);
    this._updateForm('bouldering_grade');
  }

  set climbing_grade(value){
    this.setclimbing_grade(value);
    this._updateForm('climbing_grade');
  }

  set monday(value){
    this.setmonday(value);
    this._updateForm('monday');
  }

  set tuesday(value){
    this.settuesday(value);
    this._updateForm('tuesday');
  }

  set wednesday(value){
    this.setwednesday(value);
    this._updateForm('wednesday');
  }

  set thursday(value){
    this.setthursday(value);
    this._updateForm('thursday');
  }

  set friday(value){
    this.setfriday(value);
    this._updateForm('friday');
  }

  set saturday(value){
    this.setsaturday(value);
    this._updateForm('saturday');
  }

  set sunday(value){
    this.setsunday(value);
    this._updateForm('sunday');
  }

  set workout_plan(value){
    this.setworkout_plan(value);
    this._updateForm('workout_plan');
  }

  set workout_points(value){
    this.setworkout_points(value);
    this._updateForm('workout_points');
  }

  set gyms(value){
    this.setgyms(value);
    this._updateForm('gyms');
  }

  set equipment(value){
    this.setequipment(value);
    this._updateForm('equipment');
  }


  setid(value){
    this.validate(value, UserSettings.fields.id);
    this._toManyFields.forEach(([x, fn]) => x.setFilter({[fn]: value}));
    this._id = this.parseValue(value, UserSettings.fields.id);
  }

  setuser(value){
    this.validate(value, UserSettings.fields.user);
    this._user.setIds(this.parseValue(value, UserSettings.fields.user));
  }

  setbouldering_grade(value){
    this.validate(value, UserSettings.fields.bouldering_grade);
    this._bouldering_grade = this.parseValue(value, UserSettings.fields.bouldering_grade);
  }

  setclimbing_grade(value){
    this.validate(value, UserSettings.fields.climbing_grade);
    this._climbing_grade = this.parseValue(value, UserSettings.fields.climbing_grade);
  }

  setmonday(value){
    this.validate(value, UserSettings.fields.monday);
    this._monday = this.parseValue(value, UserSettings.fields.monday);
  }

  settuesday(value){
    this.validate(value, UserSettings.fields.tuesday);
    this._tuesday = this.parseValue(value, UserSettings.fields.tuesday);
  }

  setwednesday(value){
    this.validate(value, UserSettings.fields.wednesday);
    this._wednesday = this.parseValue(value, UserSettings.fields.wednesday);
  }

  setthursday(value){
    this.validate(value, UserSettings.fields.thursday);
    this._thursday = this.parseValue(value, UserSettings.fields.thursday);
  }

  setfriday(value){
    this.validate(value, UserSettings.fields.friday);
    this._friday = this.parseValue(value, UserSettings.fields.friday);
  }

  setsaturday(value){
    this.validate(value, UserSettings.fields.saturday);
    this._saturday = this.parseValue(value, UserSettings.fields.saturday);
  }

  setsunday(value){
    this.validate(value, UserSettings.fields.sunday);
    this._sunday = this.parseValue(value, UserSettings.fields.sunday);
  }

  setworkout_plan(value){
    this.validate(value, UserSettings.fields.workout_plan);
    this._workout_plan = this.parseValue(value, UserSettings.fields.workout_plan);
  }

  setworkout_points(value){
    this.validate(value, UserSettings.fields.workout_points);
    this._workout_points = this.parseValue(value, UserSettings.fields.workout_points);
  }

  setgyms(value){
    this.validate(value, UserSettings.fields.gyms);
    this._gyms.setIds(this.parseValue(value, UserSettings.fields.gyms));
  }

  setequipment(value){
    this.validate(value, UserSettings.fields.equipment);
    this._equipment.setIds(this.parseValue(value, UserSettings.fields.equipment));
  }


  get id(){
    return this._id;
  }

  get user(){
    return this._user.length > 0 ? this._user[0] : this._user.new();
  }

  get bouldering_grade(){
    return this._bouldering_grade;
  }

  get climbing_grade(){
    return this._climbing_grade;
  }

  get monday(){
    return this._monday;
  }

  get tuesday(){
    return this._tuesday;
  }

  get wednesday(){
    return this._wednesday;
  }

  get thursday(){
    return this._thursday;
  }

  get friday(){
    return this._friday;
  }

  get saturday(){
    return this._saturday;
  }

  get sunday(){
    return this._sunday;
  }

  get workout_plan(){
    return this._workout_plan;
  }

  get workout_points(){
    return this._workout_points;
  }

  get gyms(){
    return this._gyms;
  }

  get equipment(){
    return this._equipment;
  }

}