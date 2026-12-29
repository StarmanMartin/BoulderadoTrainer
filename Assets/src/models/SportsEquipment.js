import {SdcModel, SdcQuerySet} from 'sdc_client';

export default class SportsEquipment extends SdcModel {


  static fields = {
      "guests": {
        "type": "ManyToManyField",
        "required": false,
        "max_length": null,
        "is_relation": true,
        "many_to_many": true,
        "one_to_many": false,
        "many_to_one": false,
        "one_to_one": false,
        "related_model": "UserSettings",
        "remote_field": "equipment",
        "reverse_relation": true
      },
      "exercise_set": {
        "type": "ManyToManyField",
        "required": false,
        "max_length": null,
        "is_relation": true,
        "many_to_many": true,
        "one_to_many": false,
        "many_to_one": false,
        "one_to_one": false,
        "related_model": "Exercise",
        "remote_field": "equipment",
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
      "name_en": {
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
      "name_de": {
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
      "weight": {
        "type": "FloatField",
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
    super("SportsEquipment");
    this._toManyFields = [];
    this._guests = new SdcQuerySet('UserSettings', { equipment: this.id });
    this._toManyFields.push([this._guests, 'equipment']);
    this._exercise_set = new SdcQuerySet('Exercise', { equipment: this.id });
    this._toManyFields.push([this._exercise_set, 'equipment']);
    this._id = null;
    this._name_en = null;
    this._name_de = null;
    this._weight = null;
    this._image = null;
    this.setValues(data || {});
  }

  setValues(data = {}) {
    data.id ??= data.pk ?? null;
    try {
    this.guests.setFilter({ equipment:  data.id });
    this.guests = data.guests || [];
    } catch {} 
    try {
    this.exercise_set.setFilter({ equipment:  data.id });
    this.exercise_set = data.exercise_set || [];
    } catch {} 
    try {
      this.id = data.id ?? null;
    } catch {} 
    try {
      this.name_en = data.name_en ?? null;
    } catch {} 
    try {
      this.name_de = data.name_de ?? null;
    } catch {} 
    try {
      this.weight = data.weight ?? null;
    } catch {} 
    try {
      this.image = data.image ?? null;
    } catch {} 
  }

  set guests(value){
    this.setguests(value);
    this._updateForm('guests');
  }

  set exercise_set(value){
    this.setexercise_set(value);
    this._updateForm('exercise_set');
  }

  set id(value){
    this.setid(value);
    this._updateForm('id');
  }

  set name_en(value){
    this.setname_en(value);
    this._updateForm('name_en');
  }

  set name_de(value){
    this.setname_de(value);
    this._updateForm('name_de');
  }

  set weight(value){
    this.setweight(value);
    this._updateForm('weight');
  }

  set image(value){
    this.setimage(value);
    this._updateForm('image');
  }


  setguests(value){
    this.validate(value, SportsEquipment.fields.guests);
    this._guests.setIds(this.parseValue(value, SportsEquipment.fields.guests));
  }

  setexercise_set(value){
    this.validate(value, SportsEquipment.fields.exercise_set);
    this._exercise_set.setIds(this.parseValue(value, SportsEquipment.fields.exercise_set));
  }

  setid(value){
    this.validate(value, SportsEquipment.fields.id);
    this._toManyFields.forEach(([x, fn]) => x.setFilter({[fn]: value}));
    this._id = this.parseValue(value, SportsEquipment.fields.id);
  }

  setname_en(value){
    this.validate(value, SportsEquipment.fields.name_en);
    this._name_en = this.parseValue(value, SportsEquipment.fields.name_en);
  }

  setname_de(value){
    this.validate(value, SportsEquipment.fields.name_de);
    this._name_de = this.parseValue(value, SportsEquipment.fields.name_de);
  }

  setweight(value){
    this.validate(value, SportsEquipment.fields.weight);
    this._weight = this.parseValue(value, SportsEquipment.fields.weight);
  }

  setimage(value){
    this.validate(value, SportsEquipment.fields.image);
    this._image = this.parseValue(value, SportsEquipment.fields.image);
  }


  get guests(){
    return this._guests;
  }

  get exercise_set(){
    return this._exercise_set;
  }

  get id(){
    return this._id;
  }

  get name_en(){
    return this._name_en;
  }

  get name_de(){
    return this._name_de;
  }

  get weight(){
    return this._weight;
  }

  get image(){
    return this._image;
  }

}