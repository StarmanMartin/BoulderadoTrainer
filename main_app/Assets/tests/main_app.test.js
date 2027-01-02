/**
 * @jest-environment jsdom
 */

import {test_utils} from 'sdc_client';
import {} from "#root/src/main_app/main_app.organizer.js";
import '#root/libs/sdc_tools/sdc_tools.organizer.js'
import '#root/libs/sdc_user/sdc_user.organizer.js'
import '#root/src/models/src.js'

describe('Register', () => {
    let controller;

    beforeEach(async () => {
        // Create new controller instance based on the standard process.
        controller = await test_utils.get_controller('register',
                                                  {},
                                                  '<div><h1>Controller Loaded</h1></div>');
    });

    test('Load Content', async () => {
        const user = controller.model.new();
        await user.create({ data: {
            email:"test@example.com",
            password1:"securepassword123",
            password2:"securepassword123",
            account_number:'1234qweR!11',
            main_gym: 1
        }});

        // An anonymous visitor must not read users, not even the new one.
        await expect(controller.querySet('SdcUser').load()).rejects.toMatchObject({is_error: true});

        await $.post('/sdc_view/sdc_user/sdc_login', {
            _method: 'api',
            csrfmiddlewaretoken: window.CSRF_TOKEN,
            username: 'test@example.com',
            password: 'securepassword123'
        }).catch(() => null); // The answer is a redirect with status 301.
        const settings = await controller.querySet('UserSettings').get();
        expect(settings.id).toBeGreaterThan(0);
        expect(settings.monday).toBe('no');

        const $div = $('body').find('register');
        expect($div.length).toBeGreaterThan(0);
    });

});

describe('RunNow', () => {
    let controller;

    beforeEach(async () => {
        // Create new controller instance based on the standard process.
        controller = await test_utils.get_controller('run-now',
                                                  {},
                                                  '<div><h1>Controller Loaded</h1></div>');
    });

    test('Load Content', async () => {
        const $div = $('body').find('run-now');
        expect($div.length).toBeGreaterThan(0);
    });

});

describe('PublishClimbingDate', () => {
    let controller;

    beforeEach(async () => {
        // Create new controller instance based on the standard process.
        controller = await test_utils.get_controller('publish-climbing-date',
                                                  {},
                                                  '<div><h1>Controller Loaded</h1></div>');
    });

    test('Load Content', async () => {
        const $div = $('body').find('publish-climbing-date');
        expect($div.length).toBeGreaterThan(0);
    });

});