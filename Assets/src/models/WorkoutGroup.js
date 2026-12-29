import {SdcModel, SdcQuerySet} from 'sdc_client';

export default class WorkoutGroup extends SdcModel {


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
      }
    }

  constructor(data = {}) {
    super("WorkoutGroup");
    this._toManyFields = [];
    this._id = null;
    this.setValues(data || {});
  }

  setValues(data = {}) {
    data.id ??= data.pk ?? null;
    try {
      this.id = data.id ?? null;
    } catch {} 
  }

  set id(value){
    this.setid(value);
    this._updateForm('id');
  }


  setid(value){
    this.validate(value, WorkoutGroup.fields.id);
    this._toManyFields.forEach(([x, fn]) => x.setFilter({[fn]: value}));
    this._id = this.parseValue(value, WorkoutGroup.fields.id);
  }


  get id(){
    return this._id;
  }

}