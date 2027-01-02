import {SdcModel, SdcQuerySet} from 'sdc_client';

export default class ClimbingDate extends SdcModel {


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
      "gym": {
        "type": "ForeignKey",
        "required": true,
        "max_length": null,
        "is_relation": true,
        "many_to_many": false,
        "one_to_many": false,
        "many_to_one": true,
        "one_to_one": false,
        "related_model": "Gym",
        "remote_field": "climbingdate",
        "reverse_relation": false
      },
      "date": {
        "type": "DateTimeField",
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
      "publisher": {
        "type": "ForeignKey",
        "required": true,
        "max_length": null,
        "is_relation": true,
        "many_to_many": false,
        "one_to_many": false,
        "many_to_one": true,
        "one_to_one": false,
        "related_model": "SdcUser",
        "remote_field": "published_climbing_dates",
        "reverse_relation": false
      },
      "max_participants": {
        "type": "PositiveSmallIntegerField",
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
      "description": {
        "type": "TextField",
        "required": false,
        "max_length": 500,
        "is_relation": false,
        "many_to_many": null,
        "one_to_many": null,
        "many_to_one": null,
        "one_to_one": null,
        "related_model": null,
        "remote_field": null,
        "reverse_relation": false
      },
      "kidsLt6": {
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
      "kidsLt10": {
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
      "kidsLt16": {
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
      "participants": {
        "type": "ManyToManyField",
        "required": false,
        "max_length": null,
        "is_relation": true,
        "many_to_many": true,
        "one_to_many": false,
        "many_to_one": false,
        "one_to_one": false,
        "related_model": "SdcUser",
        "remote_field": "climbing_dates",
        "reverse_relation": false
      }
    }

  constructor(data = {}) {
    super("ClimbingDate");
    this._toManyFields = [];
    this._id = null;
    this._gym = new SdcQuerySet('Gym');
    this._date = null;
    this._publisher = new SdcQuerySet('SdcUser');
    this._max_participants = null;
    this._description = null;
    this._kidsLt6 = null;
    this._kidsLt10 = null;
    this._kidsLt16 = null;
    this._boulder = null;
    this._climbing = null;
    this._bouldering_grade = null;
    this._climbing_grade = null;
    this._participants = new SdcQuerySet('SdcUser');
    this._toManyFields.push([this._participants, 'climbing_dates']);
    this.setValues(data || {});
  }

  setValues(data = {}) {
    data.id ??= data.pk ?? null;
    try {
      this.id = data.id ?? null;
    } catch {} 
    try {
      if (data.gym) { this.gym = data.gym; }
    } catch {} 
    try {
      this.date = data.date ?? null;
    } catch {} 
    try {
      if (data.publisher) { this.publisher = data.publisher; }
    } catch {} 
    try {
      this.max_participants = data.max_participants ?? null;
    } catch {} 
    try {
      this.description = data.description ?? null;
    } catch {} 
    try {
      this.kidsLt6 = data.kidsLt6 ?? null;
    } catch {} 
    try {
      this.kidsLt10 = data.kidsLt10 ?? null;
    } catch {} 
    try {
      this.kidsLt16 = data.kidsLt16 ?? null;
    } catch {} 
    try {
      this.boulder = data.boulder ?? null;
    } catch {} 
    try {
      this.climbing = data.climbing ?? null;
    } catch {} 
    try {
      this.bouldering_grade = data.bouldering_grade ?? null;
    } catch {} 
    try {
      this.climbing_grade = data.climbing_grade ?? null;
    } catch {} 
    try {
    this.participants.setFilter({ climbing_dates:  data.id });
    this.participants = data.participants || [];
    } catch {} 
  }

  set id(value){
    this.setid(value);
    this._updateForm('id');
  }

  set gym(value){
    this.setgym(value);
    this._updateForm('gym');
  }

  set date(value){
    this.setdate(value);
    this._updateForm('date');
  }

  set publisher(value){
    this.setpublisher(value);
    this._updateForm('publisher');
  }

  set max_participants(value){
    this.setmax_participants(value);
    this._updateForm('max_participants');
  }

  set description(value){
    this.setdescription(value);
    this._updateForm('description');
  }

  set kidsLt6(value){
    this.setkidsLt6(value);
    this._updateForm('kidsLt6');
  }

  set kidsLt10(value){
    this.setkidsLt10(value);
    this._updateForm('kidsLt10');
  }

  set kidsLt16(value){
    this.setkidsLt16(value);
    this._updateForm('kidsLt16');
  }

  set boulder(value){
    this.setboulder(value);
    this._updateForm('boulder');
  }

  set climbing(value){
    this.setclimbing(value);
    this._updateForm('climbing');
  }

  set bouldering_grade(value){
    this.setbouldering_grade(value);
    this._updateForm('bouldering_grade');
  }

  set climbing_grade(value){
    this.setclimbing_grade(value);
    this._updateForm('climbing_grade');
  }

  set participants(value){
    this.setparticipants(value);
    this._updateForm('participants');
  }


  setid(value){
    this.validate(value, ClimbingDate.fields.id);
    this._toManyFields.forEach(([x, fn]) => x.setFilter({[fn]: value}));
    this._id = this.parseValue(value, ClimbingDate.fields.id);
  }

  setgym(value){
    this.validate(value, ClimbingDate.fields.gym);
    this._gym.setIds(this.parseValue(value, ClimbingDate.fields.gym));
  }

  setdate(value){
    this.validate(value, ClimbingDate.fields.date);
    this._date = this.parseValue(value, ClimbingDate.fields.date);
  }

  setpublisher(value){
    this.validate(value, ClimbingDate.fields.publisher);
    this._publisher.setIds(this.parseValue(value, ClimbingDate.fields.publisher));
  }

  setmax_participants(value){
    this.validate(value, ClimbingDate.fields.max_participants);
    this._max_participants = this.parseValue(value, ClimbingDate.fields.max_participants);
  }

  setdescription(value){
    this.validate(value, ClimbingDate.fields.description);
    this._description = this.parseValue(value, ClimbingDate.fields.description);
  }

  setkidsLt6(value){
    this.validate(value, ClimbingDate.fields.kidsLt6);
    this._kidsLt6 = this.parseValue(value, ClimbingDate.fields.kidsLt6);
  }

  setkidsLt10(value){
    this.validate(value, ClimbingDate.fields.kidsLt10);
    this._kidsLt10 = this.parseValue(value, ClimbingDate.fields.kidsLt10);
  }

  setkidsLt16(value){
    this.validate(value, ClimbingDate.fields.kidsLt16);
    this._kidsLt16 = this.parseValue(value, ClimbingDate.fields.kidsLt16);
  }

  setboulder(value){
    this.validate(value, ClimbingDate.fields.boulder);
    this._boulder = this.parseValue(value, ClimbingDate.fields.boulder);
  }

  setclimbing(value){
    this.validate(value, ClimbingDate.fields.climbing);
    this._climbing = this.parseValue(value, ClimbingDate.fields.climbing);
  }

  setbouldering_grade(value){
    this.validate(value, ClimbingDate.fields.bouldering_grade);
    this._bouldering_grade = this.parseValue(value, ClimbingDate.fields.bouldering_grade);
  }

  setclimbing_grade(value){
    this.validate(value, ClimbingDate.fields.climbing_grade);
    this._climbing_grade = this.parseValue(value, ClimbingDate.fields.climbing_grade);
  }

  setparticipants(value){
    this.validate(value, ClimbingDate.fields.participants);
    this._participants.setIds(this.parseValue(value, ClimbingDate.fields.participants));
  }


  get id(){
    return this._id;
  }

  get gym(){
    return this._gym.length > 0 ? this._gym[0] : this._gym.new();
  }

  get date(){
    return this._date;
  }

  get publisher(){
    return this._publisher.length > 0 ? this._publisher[0] : this._publisher.new();
  }

  get max_participants(){
    return this._max_participants;
  }

  get description(){
    return this._description;
  }

  get kidsLt6(){
    return this._kidsLt6;
  }

  get kidsLt10(){
    return this._kidsLt10;
  }

  get kidsLt16(){
    return this._kidsLt16;
  }

  get boulder(){
    return this._boulder;
  }

  get climbing(){
    return this._climbing;
  }

  get bouldering_grade(){
    return this._bouldering_grade;
  }

  get climbing_grade(){
    return this._climbing_grade;
  }

  get participants(){
    return this._participants;
  }

}