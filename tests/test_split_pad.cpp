// Two players on ONE pad - the R36S's built-in controls split in two halves (Input devices 5 and 6).
//
// The pad is a virtual SDL joystick given the EXACT mapping the R36S reports in its log (docs/device/*):
//   GO-Super Gamepad: a:b1 b:b0 x:b2 y:b3, dpup b8 dpdown b9 dpleft b10 dpright b11, back b12 start b13,
//   leftx a0 lefty a1 rightx a2 righty a3
// so the raw button and axis numbers pressed here are the ones the console's buttons produce.
//
// Player one (PAD LEFT, device 5): d-pad and left stick. Player two (PAD RIGHT, device 6): right stick and the four
// face buttons by position - X up, B down, Y left, A right. Device 0 (every menu) keeps seeing A and B as buttons.
// PC only, like test_two_pads: virtual joysticks are SDL 2.0.14+, the device has 2.0.9.
//
//   test_split_pad.exe
#include <cstdio>
#include <string>
#include <vector>

#include <SDL.h>

#include "engine/input.h"
#include "ui/controls.h"
#include "ui/screens.h"

using namespace cr;

static int failures = 0;

static void check(bool ok, const char *what)
{
    std::printf("  %-60s %s\n", what, ok ? "ok" : "FAILED");
    if (!ok) failures++;
}

static void pump(Input &in)
{
    SDL_JoystickUpdate();
    SDL_GameControllerUpdate();
    std::vector<SDL_Event> events;
    SDL_Event ev;
    while (SDL_PollEvent(&ev)) events.push_back(ev);
    in.handleEvents(events);
    in.step();
}

// raw button numbers of the R36S pad
enum { RawB = 0, RawA = 1, RawX = 2, RawY = 3, RawUp = 8, RawDown = 9, RawLeft = 10, RawRight = 11 };

int main()
{
    if (SDL_Init(SDL_INIT_JOYSTICK | SDL_INIT_GAMECONTROLLER) != 0) {
        std::printf("test_split_pad: SDL_Init failed: %s\n", SDL_GetError());
        return 2;
    }
    const int slot = SDL_JoystickAttachVirtual(SDL_JOYSTICK_TYPE_UNKNOWN, 4, 17, 0);
    if (slot < 0) {
        std::printf("test_split_pad: cannot attach a virtual joystick: %s\n", SDL_GetError());
        SDL_Quit();
        return 2;
    }
    char guid[64];
    SDL_JoystickGetGUIDString(SDL_JoystickGetDeviceGUID(slot), guid, sizeof guid);
    const std::string mapping = std::string(guid) +
                                ",GO-Super Gamepad,a:b1,b:b0,back:b12,dpdown:b9,dpleft:b10,dpright:b11,dpup:b8,"
                                "guide:b16,leftshoulder:b4,leftstick:b14,lefttrigger:b6,leftx:a0,lefty:a1,"
                                "rightshoulder:b5,rightstick:b15,righttrigger:b7,rightx:a2,righty:a3,start:b13,x:b2,"
                                "y:b3,";
    if (SDL_GameControllerAddMapping(mapping.c_str()) < 0) {
        std::printf("test_split_pad: mapping rejected: %s\n", SDL_GetError());
        return 2;
    }
    SDL_Joystick *pad = SDL_JoystickOpen(slot);
    if (!pad) {
        std::printf("test_split_pad: cannot open the virtual joystick\n");
        return 2;
    }

    Input in;
    in.logRawButtons = false;
    in.init();
    check(in.padCount() == 1, "the game found one pad (the console's own)");
    check(SDL_IsGameController(slot) == SDL_TRUE, "it is a game controller with the R36S mapping");
    pump(in);

    // the settings: PAD LEFT and PAD RIGHT are entries 4 and 5 of the console's list -> devices 5 and 6
    UserSettings s;
    s.players = 2;
    s.control[0] = 4;
    s.control[1] = 5;
    check(playerDevice(s, 0) == 5 && playerDevice(s, 1) == 6, "PAD LEFT / PAD RIGHT are devices 5 and 6");

    struct Case {
        int raw;
        int device;
        Action act;
        const char *what;
    } faces[] = {
        {RawX, 6, ActUp, "X (top) is player two's UP"},
        {RawB, 6, ActDown, "B (bottom) is player two's DOWN"},
        {RawY, 6, ActLeft, "Y (left) is player two's LEFT"},
        {RawA, 6, ActRight, "A (right) is player two's RIGHT"},
        {RawUp, 5, ActUp, "d-pad up is player one's UP"},
        {RawDown, 5, ActDown, "d-pad down is player one's DOWN"},
        {RawLeft, 5, ActLeft, "d-pad left is player one's LEFT"},
        {RawRight, 5, ActRight, "d-pad right is player one's RIGHT"},
    };
    for (const Case &c : faces) {
        SDL_JoystickSetVirtualButton(pad, c.raw, SDL_PRESSED);
        pump(in);
        const int other = c.device == 5 ? 6 : 5;
        check(in.devicePressed(c.device, c.act) && in.deviceHeld(c.device) == c.act, c.what);
        check(in.deviceHeld(other) == 0, "  ... and the other half sees nothing");
        SDL_JoystickSetVirtualButton(pad, c.raw, SDL_RELEASED);
        pump(in);
        check(in.deviceReleased(c.device, c.act) && in.deviceHeld(c.device) == 0, "  ... released");
    }

    // the menus still read A and B as buttons (device 0), and the whole pad stays device 3
    SDL_JoystickSetVirtualButton(pad, RawA, SDL_PRESSED);
    pump(in);
    check(in.down(ActA) && !in.down(ActRight), "menus: A is still A, not a direction");
    check(in.deviceDown(3, ActA), "PAD 1 (device 3) still has A as A");
    SDL_JoystickSetVirtualButton(pad, RawA, SDL_RELEASED);
    pump(in);

    // the sticks
    SDL_JoystickSetVirtualAxis(pad, 3, -32000); // right stick up
    pump(in);
    check(in.deviceHeld(6) == ActUp && in.deviceHeld(5) == 0, "right stick up: player two only");
    check(!in.down(ActUp), "the right stick never reaches the menus' directions");
    SDL_JoystickSetVirtualAxis(pad, 0, -32000); // left stick left, at the same time
    pump(in);
    check(in.deviceHeld(5) == ActLeft, "left stick left: player one");
    check(in.deviceHeld(6) == ActUp, "  ... while player two still holds up");
    SDL_JoystickSetVirtualAxis(pad, 2, 32000); // right stick also right
    pump(in);
    check(in.deviceHeld(6) == (ActUp | ActRight), "right stick up-right: player two has both");
    SDL_JoystickSetVirtualAxis(pad, 0, 0);
    SDL_JoystickSetVirtualAxis(pad, 2, 0);
    SDL_JoystickSetVirtualAxis(pad, 3, 0);
    pump(in);
    check(in.deviceHeld(5) == 0 && in.deviceHeld(6) == 0, "sticks centred: both halves clear");

    SDL_JoystickClose(pad);
    SDL_JoystickDetachVirtual(slot);
    in.shutdown();
    SDL_Quit();
    if (failures) {
        std::printf("test_split_pad: %d FAILED\n", failures);
        return 1;
    }
    std::printf("test_split_pad: OK\n");
    return 0;
}
