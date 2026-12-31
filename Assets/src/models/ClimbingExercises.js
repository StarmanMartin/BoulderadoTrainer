import {SdcModel, SdcQuerySet} from 'sdc_client';

export default class ClimbingExercises extends SdcModel {


  static fields = {
      "exerciseday_set": {
        "type": "ForeignKey",
        "required": false,
        "max_length": null,
        "is_relation": true,
        "many_to_many": false,
        "one_to_many": true,
        "many_to_one": false,
        "one_to_one": false,
        "related_model": "ExerciseDay",
        "remote_field": "climbing_exercise",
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
      "title_en": {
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
      "title_de": {
        "type": "CharField",
        "required": false,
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
      "description_en": {
        "type": "TextField",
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
      "description_de": {
        "type": "TextField",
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
      "endurance_to_maximum_strength": {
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
      "image": {
        "type": "FileField",
        "required": false,
        "max_length": 100,
        "is_relation": false,
        "many_to_many": null,
        "one_to_many": null,
        "many_to_one": null,
        "one_to_one": null,
        "related_model": null,
        "remote_field": null,
        "reverse_relation": false,
        "max_size": 5368709120,
        "allowed_types": null
      }
    }

  constructor(data = {}) {
    super("ClimbingExercises");
    this._toManyFields = [];
    this._exerciseday_set = new SdcQuerySet('ExerciseDay', { climbing_exercise: this.id });
    this._toManyFields.push([this._exerciseday_set, 'climbing_exercise']);
    this._id = null;
    this._title_en = null;
    this._title_de = null;
    this._description_en = null;
    this._description_de = null;
    this._endurance_to_maximum_strength = null;
    this._image = null;
    this.setValues(data || {});
  }

  setValues(data = {}) {
    data.id ??= data.pk ?? null;
    try {
    this.exerciseday_set.setFilter({ climbing_exercise:  data.id });
    this.exerciseday_set = data.exerciseday_set || [];
    } catch {} 
    try {
      this.id = data.id ?? null;
    } catch {} 
    try {
      this.title_en = data.title_en ?? null;
    } catch {} 
    try {
      this.title_de = data.title_de ?? null;
    } catch {} 
    try {
      this.description_en = data.description_en ?? null;
    } catch {} 
    try {
      this.description_de = data.description_de ?? null;
    } catch {} 
    try {
      this.endurance_to_maximum_strength = data.endurance_to_maximum_strength ?? null;
    } catch {} 
    try {
      this.image = data.image ?? null;
    } catch {} 
  }

  set exerciseday_set(value){
    this.setexerciseday_set(value);
    this._updateForm('exerciseday_set');
  }

  set id(value){
    this.setid(value);
    this._updateForm('id');
  }

  set title_en(value){
    this.settitle_en(value);
    this._updateForm('title_en');
  }

  set title_de(value){
    this.settitle_de(value);
    this._updateForm('title_de');
  }

  set description_en(value){
    this.setdescription_en(value);
    this._updateForm('description_en');
  }

  set description_de(value){
    this.setdescription_de(value);
    this._updateForm('description_de');
  }

  set endurance_to_maximum_strength(value){
    this.setendurance_to_maximum_strength(value);
    this._updateForm('endurance_to_maximum_strength');
  }

  set image(value){
    this.setimage(value);
    this._updateForm('image');
  }


  setexerciseday_set(value){
    this.validate(value, ClimbingExercises.fields.exerciseday_set);
    this._exerciseday_set.setIds(this.parseValue(value, ClimbingExercises.fields.exerciseday_set));
  }

  setid(value){
    this.validate(value, ClimbingExercises.fields.id);
    this._toManyFields.forEach(([x, fn]) => x.setFilter({[fn]: value}));
    this._id = this.parseValue(value, ClimbingExercises.fields.id);
  }

  settitle_en(value){
    this.validate(value, ClimbingExercises.fields.title_en);
    this._title_en = this.parseValue(value, ClimbingExercises.fields.title_en);
  }

  settitle_de(value){
    this.validate(value, ClimbingExercises.fields.title_de);
    this._title_de = this.parseValue(value, ClimbingExercises.fields.title_de);
  }

  setdescription_en(value){
    this.validate(value, ClimbingExercises.fields.description_en);
    this._description_en = this.parseValue(value, ClimbingExercises.fields.description_en);
  }

  setdescription_de(value){
    this.validate(value, ClimbingExercises.fields.description_de);
    this._description_de = this.parseValue(value, ClimbingExercises.fields.description_de);
  }

  setendurance_to_maximum_strength(value){
    this.validate(value, ClimbingExercises.fields.endurance_to_maximum_strength);
    this._endurance_to_maximum_strength = this.parseValue(value, ClimbingExercises.fields.endurance_to_maximum_strength);
  }

  setimage(value){
    this.validate(value, ClimbingExercises.fields.image);
    this._image = this.parseValue(value, ClimbingExercises.fields.image);
  }


  get exerciseday_set(){
    return this._exerciseday_set;
  }

  get id(){
    return this._id;
  }

  get title_en(){
    return this._title_en;
  }

  get title_de(){
    return this._title_de;
  }

  get description_en(){
    return this._description_en;
  }

  get description_de(){
    return this._description_de;
  }

  get endurance_to_maximum_strength(){
    return this._endurance_to_maximum_strength;
  }

  get image(){
    return this._image;
  }

}