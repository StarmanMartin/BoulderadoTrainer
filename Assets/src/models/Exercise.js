import {SdcModel, SdcQuerySet} from 'sdc_client';

export default class Exercise extends SdcModel {


  static fields = {
      "used_in": {
        "type": "ForeignKey",
        "required": false,
        "max_length": null,
        "is_relation": true,
        "many_to_many": false,
        "one_to_many": true,
        "many_to_one": false,
        "one_to_one": false,
        "related_model": "ExerciseElement",
        "remote_field": "exercise",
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
      "help_text_en": {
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
      "help_text_de": {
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
      },
      "strain_arms": {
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
      "strain_legs": {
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
      "strain_core": {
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
      "intensity_factor": {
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
      "warm": {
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
      "cool": {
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
      "main": {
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
        "remote_field": "exercise",
        "reverse_relation": false
      }
    }

  constructor(data = {}) {
    super("Exercise");
    this._toManyFields = [];
    this._used_in = new SdcQuerySet('ExerciseElement', { exercise: this.id });
    this._toManyFields.push([this._used_in, 'exercise']);
    this._id = null;
    this._name_en = null;
    this._help_text_en = null;
    this._name_de = null;
    this._help_text_de = null;
    this._image = null;
    this._strain_arms = null;
    this._strain_legs = null;
    this._strain_core = null;
    this._endurance_to_maximum_strength = null;
    this._intensity_factor = null;
    this._e_type = null;
    this._warm = null;
    this._cool = null;
    this._main = null;
    this._equipment = new SdcQuerySet('SportsEquipment');
    this._toManyFields.push([this._equipment, 'exercise']);
    this.setValues(data || {});
  }

  setValues(data = {}) {
    data.id ??= data.pk ?? null;
    try {
    this.used_in.setFilter({ exercise:  data.id });
    this.used_in = data.used_in || [];
    } catch {} 
    try {
      this.id = data.id ?? null;
    } catch {} 
    try {
      this.name_en = data.name_en ?? null;
    } catch {} 
    try {
      this.help_text_en = data.help_text_en ?? null;
    } catch {} 
    try {
      this.name_de = data.name_de ?? null;
    } catch {} 
    try {
      this.help_text_de = data.help_text_de ?? null;
    } catch {} 
    try {
      this.image = data.image ?? null;
    } catch {} 
    try {
      this.strain_arms = data.strain_arms ?? null;
    } catch {} 
    try {
      this.strain_legs = data.strain_legs ?? null;
    } catch {} 
    try {
      this.strain_core = data.strain_core ?? null;
    } catch {} 
    try {
      this.endurance_to_maximum_strength = data.endurance_to_maximum_strength ?? null;
    } catch {} 
    try {
      this.intensity_factor = data.intensity_factor ?? null;
    } catch {} 
    try {
      this.e_type = data.e_type ?? null;
    } catch {} 
    try {
      this.warm = data.warm ?? null;
    } catch {} 
    try {
      this.cool = data.cool ?? null;
    } catch {} 
    try {
      this.main = data.main ?? null;
    } catch {} 
    try {
    this.equipment.setFilter({ exercise:  data.id });
    this.equipment = data.equipment || [];
    } catch {} 
  }

  set used_in(value){
    this.setused_in(value);
    this._updateForm('used_in');
  }

  set id(value){
    this.setid(value);
    this._updateForm('id');
  }

  set name_en(value){
    this.setname_en(value);
    this._updateForm('name_en');
  }

  set help_text_en(value){
    this.sethelp_text_en(value);
    this._updateForm('help_text_en');
  }

  set name_de(value){
    this.setname_de(value);
    this._updateForm('name_de');
  }

  set help_text_de(value){
    this.sethelp_text_de(value);
    this._updateForm('help_text_de');
  }

  set image(value){
    this.setimage(value);
    this._updateForm('image');
  }

  set strain_arms(value){
    this.setstrain_arms(value);
    this._updateForm('strain_arms');
  }

  set strain_legs(value){
    this.setstrain_legs(value);
    this._updateForm('strain_legs');
  }

  set strain_core(value){
    this.setstrain_core(value);
    this._updateForm('strain_core');
  }

  set endurance_to_maximum_strength(value){
    this.setendurance_to_maximum_strength(value);
    this._updateForm('endurance_to_maximum_strength');
  }

  set intensity_factor(value){
    this.setintensity_factor(value);
    this._updateForm('intensity_factor');
  }

  set e_type(value){
    this.sete_type(value);
    this._updateForm('e_type');
  }

  set warm(value){
    this.setwarm(value);
    this._updateForm('warm');
  }

  set cool(value){
    this.setcool(value);
    this._updateForm('cool');
  }

  set main(value){
    this.setmain(value);
    this._updateForm('main');
  }

  set equipment(value){
    this.setequipment(value);
    this._updateForm('equipment');
  }


  setused_in(value){
    this.validate(value, Exercise.fields.used_in);
    this._used_in.setIds(this.parseValue(value, Exercise.fields.used_in));
  }

  setid(value){
    this.validate(value, Exercise.fields.id);
    this._toManyFields.forEach(([x, fn]) => x.setFilter({[fn]: value}));
    this._id = this.parseValue(value, Exercise.fields.id);
  }

  setname_en(value){
    this.validate(value, Exercise.fields.name_en);
    this._name_en = this.parseValue(value, Exercise.fields.name_en);
  }

  sethelp_text_en(value){
    this.validate(value, Exercise.fields.help_text_en);
    this._help_text_en = this.parseValue(value, Exercise.fields.help_text_en);
  }

  setname_de(value){
    this.validate(value, Exercise.fields.name_de);
    this._name_de = this.parseValue(value, Exercise.fields.name_de);
  }

  sethelp_text_de(value){
    this.validate(value, Exercise.fields.help_text_de);
    this._help_text_de = this.parseValue(value, Exercise.fields.help_text_de);
  }

  setimage(value){
    this.validate(value, Exercise.fields.image);
    this._image = this.parseValue(value, Exercise.fields.image);
  }

  setstrain_arms(value){
    this.validate(value, Exercise.fields.strain_arms);
    this._strain_arms = this.parseValue(value, Exercise.fields.strain_arms);
  }

  setstrain_legs(value){
    this.validate(value, Exercise.fields.strain_legs);
    this._strain_legs = this.parseValue(value, Exercise.fields.strain_legs);
  }

  setstrain_core(value){
    this.validate(value, Exercise.fields.strain_core);
    this._strain_core = this.parseValue(value, Exercise.fields.strain_core);
  }

  setendurance_to_maximum_strength(value){
    this.validate(value, Exercise.fields.endurance_to_maximum_strength);
    this._endurance_to_maximum_strength = this.parseValue(value, Exercise.fields.endurance_to_maximum_strength);
  }

  setintensity_factor(value){
    this.validate(value, Exercise.fields.intensity_factor);
    this._intensity_factor = this.parseValue(value, Exercise.fields.intensity_factor);
  }

  sete_type(value){
    this.validate(value, Exercise.fields.e_type);
    this._e_type = this.parseValue(value, Exercise.fields.e_type);
  }

  setwarm(value){
    this.validate(value, Exercise.fields.warm);
    this._warm = this.parseValue(value, Exercise.fields.warm);
  }

  setcool(value){
    this.validate(value, Exercise.fields.cool);
    this._cool = this.parseValue(value, Exercise.fields.cool);
  }

  setmain(value){
    this.validate(value, Exercise.fields.main);
    this._main = this.parseValue(value, Exercise.fields.main);
  }

  setequipment(value){
    this.validate(value, Exercise.fields.equipment);
    this._equipment.setIds(this.parseValue(value, Exercise.fields.equipment));
  }


  get used_in(){
    return this._used_in;
  }

  get id(){
    return this._id;
  }

  get name_en(){
    return this._name_en;
  }

  get help_text_en(){
    return this._help_text_en;
  }

  get name_de(){
    return this._name_de;
  }

  get help_text_de(){
    return this._help_text_de;
  }

  get image(){
    return this._image;
  }

  get strain_arms(){
    return this._strain_arms;
  }

  get strain_legs(){
    return this._strain_legs;
  }

  get strain_core(){
    return this._strain_core;
  }

  get endurance_to_maximum_strength(){
    return this._endurance_to_maximum_strength;
  }

  get intensity_factor(){
    return this._intensity_factor;
  }

  get e_type(){
    return this._e_type;
  }

  get warm(){
    return this._warm;
  }

  get cool(){
    return this._cool;
  }

  get main(){
    return this._main;
  }

  get equipment(){
    return this._equipment;
  }

}