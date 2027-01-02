import {SdcModel, SdcQuerySet} from 'sdc_client';

export default class Gym extends SdcModel {


  static fields = {
      "sdcuser_set": {
        "type": "ForeignKey",
        "required": false,
        "max_length": null,
        "is_relation": true,
        "many_to_many": false,
        "one_to_many": true,
        "many_to_one": false,
        "one_to_one": false,
        "related_model": "SdcUser",
        "remote_field": "main_gym",
        "reverse_relation": true
      },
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
        "remote_field": "gyms",
        "reverse_relation": true
      },
      "climbingdate_set": {
        "type": "ForeignKey",
        "required": false,
        "max_length": null,
        "is_relation": true,
        "many_to_many": false,
        "one_to_many": true,
        "many_to_one": false,
        "one_to_one": false,
        "related_model": "ClimbingDate",
        "remote_field": "gym",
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
      "name": {
        "type": "CharField",
        "required": true,
        "max_length": 100,
        "is_relation": false,
        "many_to_many": null,
        "one_to_many": null,
        "many_to_one": null,
        "one_to_one": null,
        "related_model": null,
        "remote_field": null,
        "reverse_relation": false
      },
      "url": {
        "type": "CharField",
        "required": true,
        "max_length": 200,
        "is_relation": false,
        "many_to_many": null,
        "one_to_many": null,
        "many_to_one": null,
        "one_to_one": null,
        "related_model": null,
        "remote_field": null,
        "reverse_relation": false
      },
      "street": {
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
      "city": {
        "type": "CharField",
        "required": true,
        "max_length": 100,
        "is_relation": false,
        "many_to_many": null,
        "one_to_many": null,
        "many_to_one": null,
        "one_to_one": null,
        "related_model": null,
        "remote_field": null,
        "reverse_relation": false
      },
      "state": {
        "type": "CharField",
        "required": false,
        "max_length": 100,
        "is_relation": false,
        "many_to_many": null,
        "one_to_many": null,
        "many_to_one": null,
        "one_to_one": null,
        "related_model": null,
        "remote_field": null,
        "reverse_relation": false
      },
      "postal_code": {
        "type": "CharField",
        "required": true,
        "max_length": 20,
        "is_relation": false,
        "many_to_many": null,
        "one_to_many": null,
        "many_to_one": null,
        "one_to_one": null,
        "related_model": null,
        "remote_field": null,
        "reverse_relation": false
      },
      "country": {
        "type": "CharField",
        "required": true,
        "max_length": 100,
        "is_relation": false,
        "many_to_many": null,
        "one_to_many": null,
        "many_to_one": null,
        "one_to_one": null,
        "related_model": null,
        "remote_field": null,
        "reverse_relation": false
      },
      "boulder": {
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
      "climbing": {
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
      "training_area": {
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
      "scale_boulder": {
        "type": "CharField",
        "required": true,
        "max_length": 20,
        "is_relation": false,
        "many_to_many": null,
        "one_to_many": null,
        "many_to_one": null,
        "one_to_one": null,
        "related_model": null,
        "remote_field": null,
        "reverse_relation": false
      }
    }

  constructor(data = {}) {
    super("Gym");
    this._toManyFields = [];
    this._sdcuser_set = new SdcQuerySet('SdcUser', { main_gym: this.id });
    this._toManyFields.push([this._sdcuser_set, 'main_gym']);
    this._guests = new SdcQuerySet('UserSettings', { gyms: this.id });
    this._toManyFields.push([this._guests, 'gyms']);
    this._climbingdate_set = new SdcQuerySet('ClimbingDate', { gym: this.id });
    this._toManyFields.push([this._climbingdate_set, 'gym']);
    this._id = null;
    this._name = null;
    this._url = null;
    this._street = null;
    this._city = null;
    this._state = null;
    this._postal_code = null;
    this._country = null;
    this._boulder = null;
    this._climbing = null;
    this._training_area = null;
    this._scale_boulder = null;
    this.setValues(data || {});
  }

  setValues(data = {}) {
    data.id ??= data.pk ?? null;
    try {
    this.sdcuser_set.setFilter({ main_gym:  data.id });
    this.sdcuser_set = data.sdcuser_set || [];
    } catch {} 
    try {
    this.guests.setFilter({ gyms:  data.id });
    this.guests = data.guests || [];
    } catch {} 
    try {
    this.climbingdate_set.setFilter({ gym:  data.id });
    this.climbingdate_set = data.climbingdate_set || [];
    } catch {} 
    try {
      this.id = data.id ?? null;
    } catch {} 
    try {
      this.name = data.name ?? null;
    } catch {} 
    try {
      this.url = data.url ?? null;
    } catch {} 
    try {
      this.street = data.street ?? null;
    } catch {} 
    try {
      this.city = data.city ?? null;
    } catch {} 
    try {
      this.state = data.state ?? null;
    } catch {} 
    try {
      this.postal_code = data.postal_code ?? null;
    } catch {} 
    try {
      this.country = data.country ?? null;
    } catch {} 
    try {
      this.boulder = data.boulder ?? null;
    } catch {} 
    try {
      this.climbing = data.climbing ?? null;
    } catch {} 
    try {
      this.training_area = data.training_area ?? null;
    } catch {} 
    try {
      this.scale_boulder = data.scale_boulder ?? null;
    } catch {} 
  }

  set sdcuser_set(value){
    this.setsdcuser_set(value);
    this._updateForm('sdcuser_set');
  }

  set guests(value){
    this.setguests(value);
    this._updateForm('guests');
  }

  set climbingdate_set(value){
    this.setclimbingdate_set(value);
    this._updateForm('climbingdate_set');
  }

  set id(value){
    this.setid(value);
    this._updateForm('id');
  }

  set name(value){
    this.setname(value);
    this._updateForm('name');
  }

  set url(value){
    this.seturl(value);
    this._updateForm('url');
  }

  set street(value){
    this.setstreet(value);
    this._updateForm('street');
  }

  set city(value){
    this.setcity(value);
    this._updateForm('city');
  }

  set state(value){
    this.setstate(value);
    this._updateForm('state');
  }

  set postal_code(value){
    this.setpostal_code(value);
    this._updateForm('postal_code');
  }

  set country(value){
    this.setcountry(value);
    this._updateForm('country');
  }

  set boulder(value){
    this.setboulder(value);
    this._updateForm('boulder');
  }

  set climbing(value){
    this.setclimbing(value);
    this._updateForm('climbing');
  }

  set training_area(value){
    this.settraining_area(value);
    this._updateForm('training_area');
  }

  set scale_boulder(value){
    this.setscale_boulder(value);
    this._updateForm('scale_boulder');
  }


  setsdcuser_set(value){
    this.validate(value, Gym.fields.sdcuser_set);
    this._sdcuser_set.setIds(this.parseValue(value, Gym.fields.sdcuser_set));
  }

  setguests(value){
    this.validate(value, Gym.fields.guests);
    this._guests.setIds(this.parseValue(value, Gym.fields.guests));
  }

  setclimbingdate_set(value){
    this.validate(value, Gym.fields.climbingdate_set);
    this._climbingdate_set.setIds(this.parseValue(value, Gym.fields.climbingdate_set));
  }

  setid(value){
    this.validate(value, Gym.fields.id);
    this._toManyFields.forEach(([x, fn]) => x.setFilter({[fn]: value}));
    this._id = this.parseValue(value, Gym.fields.id);
  }

  setname(value){
    this.validate(value, Gym.fields.name);
    this._name = this.parseValue(value, Gym.fields.name);
  }

  seturl(value){
    this.validate(value, Gym.fields.url);
    this._url = this.parseValue(value, Gym.fields.url);
  }

  setstreet(value){
    this.validate(value, Gym.fields.street);
    this._street = this.parseValue(value, Gym.fields.street);
  }

  setcity(value){
    this.validate(value, Gym.fields.city);
    this._city = this.parseValue(value, Gym.fields.city);
  }

  setstate(value){
    this.validate(value, Gym.fields.state);
    this._state = this.parseValue(value, Gym.fields.state);
  }

  setpostal_code(value){
    this.validate(value, Gym.fields.postal_code);
    this._postal_code = this.parseValue(value, Gym.fields.postal_code);
  }

  setcountry(value){
    this.validate(value, Gym.fields.country);
    this._country = this.parseValue(value, Gym.fields.country);
  }

  setboulder(value){
    this.validate(value, Gym.fields.boulder);
    this._boulder = this.parseValue(value, Gym.fields.boulder);
  }

  setclimbing(value){
    this.validate(value, Gym.fields.climbing);
    this._climbing = this.parseValue(value, Gym.fields.climbing);
  }

  settraining_area(value){
    this.validate(value, Gym.fields.training_area);
    this._training_area = this.parseValue(value, Gym.fields.training_area);
  }

  setscale_boulder(value){
    this.validate(value, Gym.fields.scale_boulder);
    this._scale_boulder = this.parseValue(value, Gym.fields.scale_boulder);
  }


  get sdcuser_set(){
    return this._sdcuser_set;
  }

  get guests(){
    return this._guests;
  }

  get climbingdate_set(){
    return this._climbingdate_set;
  }

  get id(){
    return this._id;
  }

  get name(){
    return this._name;
  }

  get url(){
    return this._url;
  }

  get street(){
    return this._street;
  }

  get city(){
    return this._city;
  }

  get state(){
    return this._state;
  }

  get postal_code(){
    return this._postal_code;
  }

  get country(){
    return this._country;
  }

  get boulder(){
    return this._boulder;
  }

  get climbing(){
    return this._climbing;
  }

  get training_area(){
    return this._training_area;
  }

  get scale_boulder(){
    return this._scale_boulder;
  }

}