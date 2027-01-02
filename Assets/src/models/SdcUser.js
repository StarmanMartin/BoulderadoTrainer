import {SdcModel, SdcQuerySet} from 'sdc_client';

export default class SdcUser extends SdcModel {


  static fields = {
      "logentry_set": {
        "type": "ForeignKey",
        "required": false,
        "max_length": null,
        "is_relation": true,
        "many_to_many": false,
        "one_to_many": true,
        "many_to_one": false,
        "one_to_one": false,
        "related_model": "LogEntry",
        "remote_field": "user",
        "reverse_relation": true
      },
      "settings": {
        "type": "OneToOneField",
        "required": false,
        "max_length": null,
        "is_relation": true,
        "many_to_many": false,
        "one_to_many": false,
        "many_to_one": false,
        "one_to_one": true,
        "related_model": "UserSettings",
        "remote_field": "user",
        "reverse_relation": true
      },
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
        "remote_field": "user",
        "reverse_relation": true
      },
      "workout_logs": {
        "type": "ForeignKey",
        "required": false,
        "max_length": null,
        "is_relation": true,
        "many_to_many": false,
        "one_to_many": true,
        "many_to_one": false,
        "one_to_one": false,
        "related_model": "WorkoutLog",
        "remote_field": "user",
        "reverse_relation": true
      },
      "workout_progress": {
        "type": "OneToOneField",
        "required": false,
        "max_length": null,
        "is_relation": true,
        "many_to_many": false,
        "one_to_many": false,
        "many_to_one": false,
        "one_to_one": true,
        "related_model": "WorkoutProgress",
        "remote_field": "user",
        "reverse_relation": true
      },
      "published_climbing_dates": {
        "type": "ForeignKey",
        "required": false,
        "max_length": null,
        "is_relation": true,
        "many_to_many": false,
        "one_to_many": true,
        "many_to_one": false,
        "one_to_one": false,
        "related_model": "ClimbingDate",
        "remote_field": "publisher",
        "reverse_relation": true
      },
      "climbing_dates": {
        "type": "ManyToManyField",
        "required": false,
        "max_length": null,
        "is_relation": true,
        "many_to_many": true,
        "one_to_many": false,
        "many_to_one": false,
        "one_to_one": false,
        "related_model": "ClimbingDate",
        "remote_field": "participants",
        "reverse_relation": true
      },
      "sdc_api_tokens": {
        "type": "ForeignKey",
        "required": false,
        "max_length": null,
        "is_relation": true,
        "many_to_many": false,
        "one_to_many": true,
        "many_to_one": false,
        "one_to_one": false,
        "related_model": "ApiToken",
        "remote_field": "user",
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
      "last_login": {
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
      "is_superuser": {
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
      "email": {
        "type": "CharField",
        "required": true,
        "max_length": 254,
        "is_relation": false,
        "many_to_many": null,
        "one_to_many": null,
        "many_to_one": null,
        "one_to_one": null,
        "related_model": null,
        "remote_field": null,
        "reverse_relation": false
      },
      "display_name": {
        "type": "CharField",
        "required": false,
        "max_length": 50,
        "is_relation": false,
        "many_to_many": null,
        "one_to_many": null,
        "many_to_one": null,
        "one_to_one": null,
        "related_model": null,
        "remote_field": null,
        "reverse_relation": false
      },
      "account_number": {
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
      "is_active": {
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
      "is_staff": {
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
      "is_confirmed": {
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
      "email_confirmed": {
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
      "main_gym": {
        "type": "ForeignKey",
        "required": false,
        "max_length": null,
        "is_relation": true,
        "many_to_many": false,
        "one_to_many": false,
        "many_to_one": true,
        "one_to_one": false,
        "related_model": "Gym",
        "remote_field": "sdcuser",
        "reverse_relation": false
      },
      "groups": {
        "type": "ManyToManyField",
        "required": false,
        "max_length": null,
        "is_relation": true,
        "many_to_many": true,
        "one_to_many": false,
        "many_to_one": false,
        "one_to_one": false,
        "related_model": "Group",
        "remote_field": "user",
        "reverse_relation": false
      },
      "user_permissions": {
        "type": "ManyToManyField",
        "required": false,
        "max_length": null,
        "is_relation": true,
        "many_to_many": true,
        "one_to_many": false,
        "many_to_one": false,
        "one_to_one": false,
        "related_model": "Permission",
        "remote_field": "user",
        "reverse_relation": false
      }
    }

  constructor(data = {}) {
    super("SdcUser");
    this._toManyFields = [];
    this._logentry_set = new SdcQuerySet('LogEntry', { user: this.id });
    this._toManyFields.push([this._logentry_set, 'user']);
    this._settings = new SdcQuerySet('UserSettings', { user: this.id });
    this._toManyFields.push([this._settings, 'user']);
    this._exerciseday_set = new SdcQuerySet('ExerciseDay', { user: this.id });
    this._toManyFields.push([this._exerciseday_set, 'user']);
    this._workout_logs = new SdcQuerySet('WorkoutLog', { user: this.id });
    this._toManyFields.push([this._workout_logs, 'user']);
    this._workout_progress = new SdcQuerySet('WorkoutProgress', { user: this.id });
    this._toManyFields.push([this._workout_progress, 'user']);
    this._published_climbing_dates = new SdcQuerySet('ClimbingDate', { publisher: this.id });
    this._toManyFields.push([this._published_climbing_dates, 'publisher']);
    this._climbing_dates = new SdcQuerySet('ClimbingDate', { participants: this.id });
    this._toManyFields.push([this._climbing_dates, 'participants']);
    this._sdc_api_tokens = new SdcQuerySet('ApiToken', { user: this.id });
    this._toManyFields.push([this._sdc_api_tokens, 'user']);
    this._id = null;
    this._last_login = null;
    this._is_superuser = null;
    this._email = null;
    this._display_name = null;
    this._account_number = null;
    this._is_active = null;
    this._is_staff = null;
    this._is_confirmed = null;
    this._email_confirmed = null;
    this._main_gym = new SdcQuerySet('Gym');
    this._groups = new SdcQuerySet('Group');
    this._toManyFields.push([this._groups, 'user']);
    this._user_permissions = new SdcQuerySet('Permission');
    this._toManyFields.push([this._user_permissions, 'user']);
    this.setValues(data || {});
  }

  setValues(data = {}) {
    data.id ??= data.pk ?? null;
    try {
    this.logentry_set.setFilter({ user:  data.id });
    this.logentry_set = data.logentry_set || [];
    } catch {} 
    try {
    this.settings.setFilter({ user:  data.id });
    this.settings = data.settings || [];
    } catch {} 
    try {
    this.exerciseday_set.setFilter({ user:  data.id });
    this.exerciseday_set = data.exerciseday_set || [];
    } catch {} 
    try {
    this.workout_logs.setFilter({ user:  data.id });
    this.workout_logs = data.workout_logs || [];
    } catch {} 
    try {
    this.workout_progress.setFilter({ user:  data.id });
    this.workout_progress = data.workout_progress || [];
    } catch {} 
    try {
    this.published_climbing_dates.setFilter({ publisher:  data.id });
    this.published_climbing_dates = data.published_climbing_dates || [];
    } catch {} 
    try {
    this.climbing_dates.setFilter({ participants:  data.id });
    this.climbing_dates = data.climbing_dates || [];
    } catch {} 
    try {
    this.sdc_api_tokens.setFilter({ user:  data.id });
    this.sdc_api_tokens = data.sdc_api_tokens || [];
    } catch {} 
    try {
      this.id = data.id ?? null;
    } catch {} 
    try {
      this.last_login = data.last_login ?? null;
    } catch {} 
    try {
      this.is_superuser = data.is_superuser ?? null;
    } catch {} 
    try {
      this.email = data.email ?? null;
    } catch {} 
    try {
      this.display_name = data.display_name ?? null;
    } catch {} 
    try {
      this.account_number = data.account_number ?? null;
    } catch {} 
    try {
      this.is_active = data.is_active ?? null;
    } catch {} 
    try {
      this.is_staff = data.is_staff ?? null;
    } catch {} 
    try {
      this.is_confirmed = data.is_confirmed ?? null;
    } catch {} 
    try {
      this.email_confirmed = data.email_confirmed ?? null;
    } catch {} 
    try {
      if (data.main_gym) { this.main_gym = data.main_gym; }
    } catch {} 
    try {
    this.groups.setFilter({ user:  data.id });
    this.groups = data.groups || [];
    } catch {} 
    try {
    this.user_permissions.setFilter({ user:  data.id });
    this.user_permissions = data.user_permissions || [];
    } catch {} 
  }

  set logentry_set(value){
    this.setlogentry_set(value);
    this._updateForm('logentry_set');
  }

  set settings(value){
    this.setsettings(value);
    this._updateForm('settings');
  }

  set exerciseday_set(value){
    this.setexerciseday_set(value);
    this._updateForm('exerciseday_set');
  }

  set workout_logs(value){
    this.setworkout_logs(value);
    this._updateForm('workout_logs');
  }

  set workout_progress(value){
    this.setworkout_progress(value);
    this._updateForm('workout_progress');
  }

  set published_climbing_dates(value){
    this.setpublished_climbing_dates(value);
    this._updateForm('published_climbing_dates');
  }

  set climbing_dates(value){
    this.setclimbing_dates(value);
    this._updateForm('climbing_dates');
  }

  set sdc_api_tokens(value){
    this.setsdc_api_tokens(value);
    this._updateForm('sdc_api_tokens');
  }

  set id(value){
    this.setid(value);
    this._updateForm('id');
  }

  set last_login(value){
    this.setlast_login(value);
    this._updateForm('last_login');
  }

  set is_superuser(value){
    this.setis_superuser(value);
    this._updateForm('is_superuser');
  }

  set email(value){
    this.setemail(value);
    this._updateForm('email');
  }

  set display_name(value){
    this.setdisplay_name(value);
    this._updateForm('display_name');
  }

  set account_number(value){
    this.setaccount_number(value);
    this._updateForm('account_number');
  }

  set is_active(value){
    this.setis_active(value);
    this._updateForm('is_active');
  }

  set is_staff(value){
    this.setis_staff(value);
    this._updateForm('is_staff');
  }

  set is_confirmed(value){
    this.setis_confirmed(value);
    this._updateForm('is_confirmed');
  }

  set email_confirmed(value){
    this.setemail_confirmed(value);
    this._updateForm('email_confirmed');
  }

  set main_gym(value){
    this.setmain_gym(value);
    this._updateForm('main_gym');
  }

  set groups(value){
    this.setgroups(value);
    this._updateForm('groups');
  }

  set user_permissions(value){
    this.setuser_permissions(value);
    this._updateForm('user_permissions');
  }


  setlogentry_set(value){
    this.validate(value, SdcUser.fields.logentry_set);
    this._logentry_set.setIds(this.parseValue(value, SdcUser.fields.logentry_set));
  }

  setsettings(value){
    this.validate(value, SdcUser.fields.settings);
    this._settings.setIds(this.parseValue(value, SdcUser.fields.settings));
  }

  setexerciseday_set(value){
    this.validate(value, SdcUser.fields.exerciseday_set);
    this._exerciseday_set.setIds(this.parseValue(value, SdcUser.fields.exerciseday_set));
  }

  setworkout_logs(value){
    this.validate(value, SdcUser.fields.workout_logs);
    this._workout_logs.setIds(this.parseValue(value, SdcUser.fields.workout_logs));
  }

  setworkout_progress(value){
    this.validate(value, SdcUser.fields.workout_progress);
    this._workout_progress.setIds(this.parseValue(value, SdcUser.fields.workout_progress));
  }

  setpublished_climbing_dates(value){
    this.validate(value, SdcUser.fields.published_climbing_dates);
    this._published_climbing_dates.setIds(this.parseValue(value, SdcUser.fields.published_climbing_dates));
  }

  setclimbing_dates(value){
    this.validate(value, SdcUser.fields.climbing_dates);
    this._climbing_dates.setIds(this.parseValue(value, SdcUser.fields.climbing_dates));
  }

  setsdc_api_tokens(value){
    this.validate(value, SdcUser.fields.sdc_api_tokens);
    this._sdc_api_tokens.setIds(this.parseValue(value, SdcUser.fields.sdc_api_tokens));
  }

  setid(value){
    this.validate(value, SdcUser.fields.id);
    this._toManyFields.forEach(([x, fn]) => x.setFilter({[fn]: value}));
    this._id = this.parseValue(value, SdcUser.fields.id);
  }

  setlast_login(value){
    this.validate(value, SdcUser.fields.last_login);
    this._last_login = this.parseValue(value, SdcUser.fields.last_login);
  }

  setis_superuser(value){
    this.validate(value, SdcUser.fields.is_superuser);
    this._is_superuser = this.parseValue(value, SdcUser.fields.is_superuser);
  }

  setemail(value){
    this.validate(value, SdcUser.fields.email);
    this._email = this.parseValue(value, SdcUser.fields.email);
  }

  setdisplay_name(value){
    this.validate(value, SdcUser.fields.display_name);
    this._display_name = this.parseValue(value, SdcUser.fields.display_name);
  }

  setaccount_number(value){
    this.validate(value, SdcUser.fields.account_number);
    this._account_number = this.parseValue(value, SdcUser.fields.account_number);
  }

  setis_active(value){
    this.validate(value, SdcUser.fields.is_active);
    this._is_active = this.parseValue(value, SdcUser.fields.is_active);
  }

  setis_staff(value){
    this.validate(value, SdcUser.fields.is_staff);
    this._is_staff = this.parseValue(value, SdcUser.fields.is_staff);
  }

  setis_confirmed(value){
    this.validate(value, SdcUser.fields.is_confirmed);
    this._is_confirmed = this.parseValue(value, SdcUser.fields.is_confirmed);
  }

  setemail_confirmed(value){
    this.validate(value, SdcUser.fields.email_confirmed);
    this._email_confirmed = this.parseValue(value, SdcUser.fields.email_confirmed);
  }

  setmain_gym(value){
    this.validate(value, SdcUser.fields.main_gym);
    this._main_gym.setIds(this.parseValue(value, SdcUser.fields.main_gym));
  }

  setgroups(value){
    this.validate(value, SdcUser.fields.groups);
    this._groups.setIds(this.parseValue(value, SdcUser.fields.groups));
  }

  setuser_permissions(value){
    this.validate(value, SdcUser.fields.user_permissions);
    this._user_permissions.setIds(this.parseValue(value, SdcUser.fields.user_permissions));
  }


  get logentry_set(){
    return this._logentry_set;
  }

  get settings(){
    return this._settings;
  }

  get exerciseday_set(){
    return this._exerciseday_set;
  }

  get workout_logs(){
    return this._workout_logs;
  }

  get workout_progress(){
    return this._workout_progress;
  }

  get published_climbing_dates(){
    return this._published_climbing_dates;
  }

  get climbing_dates(){
    return this._climbing_dates;
  }

  get sdc_api_tokens(){
    return this._sdc_api_tokens;
  }

  get id(){
    return this._id;
  }

  get last_login(){
    return this._last_login;
  }

  get is_superuser(){
    return this._is_superuser;
  }

  get email(){
    return this._email;
  }

  get display_name(){
    return this._display_name;
  }

  get account_number(){
    return this._account_number;
  }

  get is_active(){
    return this._is_active;
  }

  get is_staff(){
    return this._is_staff;
  }

  get is_confirmed(){
    return this._is_confirmed;
  }

  get email_confirmed(){
    return this._email_confirmed;
  }

  get main_gym(){
    return this._main_gym.length > 0 ? this._main_gym[0] : this._main_gym.new();
  }

  get groups(){
    return this._groups;
  }

  get user_permissions(){
    return this._user_permissions;
  }

}