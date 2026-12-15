# Reusable components: custom containers with triggers

This recipe extends [basic-app.md](basic-app.md). A **Zones** button on the main screen opens a Zones screen. It shows seven zones of the pool facility, such as Pool, Spa and Sauna, as cards in a vertically scrolling list. Each card is an instance of one custom container with a name, a simulated temperature, a pressed look and a selection marker. Tapping a card marks it and shows it above the list. A **Back** button returns to the main screen.

**Contents:** When to use what · FlexButton from code · 1. Texts and typographies · 2. Custom container · 3. Screens · 4. Model · 5. Custom container code · 6. Presenter · 7. View · 8. Check it.

The recipe covers:

- a custom container definition that combines a pressable background, texts and a selection marker;
- a custom trigger with a value: each card emits its own index when it is clicked, and screen interactions pass the index on;
- a screen custom action with a value, so that one View function handles every card;
- a custom container action with a value, `setSelected(bool)`, implemented by an interaction inside the container and callable from code or from screen interactions;
- custom container instances in a `ListLayout` inside a `ScrollableContainer`;
- setters in the custom container's user code, called in a loop from the View.

Apply basic-app first. The coordinates are for 800 × 480.

## When to use what

| You need | Use | Not |
| --- | --- | --- |
| A small, fixed set of distinct items, such as rooms or zones | Custom container instances, one per item (this recipe) | Copies of the same widgets with numbered names |
| Many rows of the same kind, or a count that comes from data | A `ScrollList` with a custom container as item template ([list.md](list.md)) | One instance per row |
| A group of widgets repeated on several screens, such as a header or a value with `-` and `+` buttons | A custom container | Copies on every screen |
| A button with a released and a pressed look | A `FlexButton` with button styles, or a `Button` with two images | Stacked images shown and hidden from C++ |
| One choice out of several, such as a unit or a mode | `RadioButton`s with the same `RadioButtonGroup` and `TriggerRadioButtonSelected` interactions, or FlexButtons with a selection marker (basic-app) | Stacked images |
| An on/off setting | A `ToggleButton`, or a `FlexButton` with `ToggleButtonTrigger` ([widgets.md](widgets.md)) | Two buttons shown and hidden |
| A disabled button | `setTouchable(false)` and a dimmed look, for example `setAlpha()` | A copy of the button |
| A card or control with more states than pressed, such as selected | A custom container with a state setter in user code | Stacked images |
| Scrolling | A `ScrollableContainer` or a `ScrollList` | Moving a container from C++ |
| Reacting to clicks | Interactions and custom triggers | Hit-testing coordinates in `handleClickEvent` |

`tgfx check` warns about the two most common mistakes. `repeated-structure` reports identical groups of widgets; make them a custom container. `image-state-stack` reports images of the same size on top of each other with all but one hidden; use a button or a custom container with a state setter.

### FlexButton from code

There is no `FlexButton` class. The generated ViewBase declares each FlexButton as nested style templates around a trigger, in the order of `ButtonStyles`, for example `touchgfx::TextButtonStyle< touchgfx::BoxWithBorderButtonStyle< touchgfx::ClickButtonTrigger > >`. Each style adds its own setters. They are in `touchgfx/containers/buttons/` under the framework's `include` folder:

| Header | Setters |
| --- | --- |
| `AbstractButtonContainer.hpp` (base of all) | `setPressed`, `getPressed`, `setAlpha`, `setAction` |
| `BoxWithBorderButtonStyle.hpp` | `setBoxWithBorderPosition`, `setBoxWithBorderColors`, `setBorderSize` |
| `ImageButtonStyle.hpp` | `setBitmaps`, `setBitmapXY` |
| `TiledImageButtonStyle.hpp` | `setTileBitmaps`, `setTileOffset` |
| `IconButtonStyle.hpp` | `setIconBitmaps`, `setIconXY` |
| `TextButtonStyle.hpp` | `setText`, `setTextPosition`, `setTextColors` |
| `WildcardTextButtonStyle.hpp` | `setWildcardText`, `setWildcardTextBuffer`, `setWildcardTextPosition`, `setWildcardTextColors` |
| `ClickButtonTrigger.hpp`, `ToggleButtonTrigger.hpp`, `RepeatButtonTrigger.hpp`, `TouchButtonTrigger.hpp` | When the action fires |

Read the generated ViewBase `.cpp` to see the calls Designer makes for a button, and repeat the position calls after changing content: `setIconBitmaps()` centers the icon, `setText()` and `setWildcardText()` stretch the text box to the whole button, and `ImageButtonStyle::setBitmaps()` resizes the button to the bitmap. To loop over FlexButtons of different types, use `touchgfx::AbstractButtonContainer*`.

## 1. Texts and typographies

Add these texts to `assets/texts/texts.xml` (see the `editing-texts` skill):

```xml
<Text Id="ZonesButton" Alignment="Center" TypographyId="Default"><Translation Language="GB">Zones</Translation></Text>
<Text Id="ZonesTitle" Alignment="Left" TypographyId="Heading"><Translation Language="GB">Zones</Translation></Text>
<Text Id="ZoneSelected" Alignment="Left" TypographyId="Default"><Translation Language="GB">Selected: &lt;value&gt;</Translation></Text>
<Text Id="CardValue" Alignment="Right" TypographyId="Default"><Translation Language="GB">&lt;value&gt;</Translation></Text>
<Text Id="ZonePool" Alignment="Left" TypographyId="Default"><Translation Language="GB">Pool</Translation></Text>
<Text Id="ZoneSpa" Alignment="Left" TypographyId="Default"><Translation Language="GB">Spa</Translation></Text>
<Text Id="ZoneKidsPool" Alignment="Left" TypographyId="Default"><Translation Language="GB">Kids pool</Translation></Text>
<Text Id="ZoneHotTub" Alignment="Left" TypographyId="Default"><Translation Language="GB">Hot tub</Translation></Text>
<Text Id="ZoneSauna" Alignment="Left" TypographyId="Default"><Translation Language="GB">Sauna</Translation></Text>
<Text Id="ZoneSteamRoom" Alignment="Left" TypographyId="Default"><Translation Language="GB">Steam room</Translation></Text>
<Text Id="ZoneColdPlunge" Alignment="Left" TypographyId="Default"><Translation Language="GB">Cold plunge</Translation></Text>
```

The code writes texts such as `Spa, 34.0 C` into the `ZoneSelected` wildcard, so add `,` to the wildcard characters of the `Default` typography:

```xml
<Typography Id="Default" Font="verdana.ttf" Size="21" Bpp="4" IsVector="no" Direction="LTR" FallbackCharacter="?" WildcardCharacterRanges="0-9" WildcardCharacters=" .,-CF" />
```

The zone names are ordinary texts, so they can be translated. The code copies a name into the wildcard, and its letters are in the font because the name texts use the same typography.

## 2. Custom container

Add the card to `Application.CustomContainerDefinitions`. A definition has a `Name`, a size and `Components`, but no `Type`. It can also declare `CustomTriggers` and `CustomActions`, and have its own `Interactions`.

```json
{
  "Name": "ZoneCard",
  "Width": 720,
  "Height": 80,
  "Components": [
    {
      "Type": "FlexButton", "Name": "cardButton", "Width": 720, "Height": 72,
      "ButtonTrigger": { "Type": "ClickButtonTrigger" },
      "ButtonStyles": [
        { "Type": "BoxWithBorderButtonStyle", "Width": 720, "Height": 72, "LockToFlexButtonSize": true, "ColorReleased": { "Red": 20, "Green": 50, "Blue": 66 }, "ColorPressed": { "Red": 30, "Green": 110, "Blue": 134 } }
      ]
    },
    { "Type": "Box", "Name": "selectedMarker", "Width": 8, "Height": 72, "Visible": false, "Color": { "Red": 66, "Green": 226, "Blue": 200 } },
    { "Type": "TextArea", "Name": "nameText", "X": 24, "Y": 23, "Width": 360, "Height": 25, "TextId": "ZonePool", "TextRotation": "0", "Color": { "Red": 245, "Green": 251, "Blue": 255 } },
    { "Type": "TextArea", "Name": "valueText", "X": 400, "Y": 23, "Width": 296, "Height": 25, "TextId": "CardValue", "TextRotation": "0", "Color": { "Red": 107, "Green": 244, "Blue": 220 }, "Wildcard1": { "UseBuffer": true, "BufferSize": 12 } }
  ],
  "CustomTriggers": [
    { "Name": "Clicked", "HasValue": true, "ValueType": "int" }
  ],
  "CustomActions": [
    { "Name": "setSelected", "HasValue": true, "ValueType": "bool" }
  ],
  "Interactions": [
    { "InteractionName": "CardClicked", "Trigger": { "Type": "TriggerClicked", "TriggerComponent": "cardButton" }, "Action": { "Type": "ActionCustom", "FunctionName": "cardClicked" } },
    { "InteractionName": "ShowSelection", "Trigger": { "Type": "TriggerWhen", "ActionCustomTypeName": "Call ZoneCard setSelected" }, "Action": { "Type": "ActionExecuteCode", "Code": "selectedMarker.setVisible(value);\nselectedMarker.invalidate();" } }
  ]
}
```

- **Pressed look.** The whole card is one `FlexButton` with a box style, so the pressed color comes from the button. The texts and the marker are drawn on top of it. They are not touchable, so a tap anywhere on the card reaches the button.
- **Selected state.** `selectedMarker` is a hidden Box that the custom action `setSelected` shows or hides. Use one widget per visual state, controlled by a setter or custom action, never several stacked copies of the card.
- **Action with a value.** A `CustomActions` entry with `"HasValue": true` and `"ValueType"` generates a public `virtual void setSelected(bool value)` in `ZoneCardBase`. The interaction with the trigger `TriggerWhen` (`setSelected is called`) becomes the body of that function, so its actions can use `value`. Here `ActionExecuteCode` runs C++ code; `\n` separates lines. It invalidates only the marker; `invalidate()` redraws the area also after the marker is hidden. The View calls `cards[zone]->setSelected(true)` (section 7), and a screen interaction can call it with `ActionCustom2` (section 3). As with triggers, the value type must be known in `ZoneCardBase.hpp`.
- **Action without an interaction.** Without a `TriggerWhen` interaction, the generated function is empty. Override it in the user class instead, like `cardClicked`.
- **Gap.** A `ListLayout` places its children edge to edge. The card is 80 high, but the button is 72, so there is an 8 px gap below each card.
- **Trigger with a value.** `"HasValue": true` and `"ValueType"` give the trigger a parameter of that C++ type. `ZoneCardBase` gets a protected `emitClickedCallback(int value)`, and the screen's interactions on the trigger can use the emitted value as `value` in their `ParameterValue`. The value type must be known in the generated `ZoneCardBase.hpp`, which includes no user headers, so use a built-in type such as `int` or `bool`, not `Model::Zone`.
- **Emitting the index.** The card's index is stored by user code (section 5), which the generated `ZoneCardBase` cannot see. So the click calls the `ActionCustom` function `cardClicked()`, and the user code emits the trigger with the index. An `ActionEmit` in the container's `Interactions` emits from `ZoneCardBase`, so its `ParameterValue` can only use what the generated class has; use it for values that are fixed or come from the container's widgets.
- **Custom trigger names.** A trigger is declared with its short `Name`, but `TriggerCustomTypeName` uses the full name `<container> <trigger> happens`, here `ZoneCard Clicked happens`, in `ActionEmit` and on the screen. With a short name, Designer cannot load the project, and `tgfx check` reports `unresolved-reference`.
- The name text has an initial `TextId` so the card looks right in Designer. The View replaces it for each instance.

## 3. Screens

Add this screen to `Application.Screens`:

```json
{
  "Name": "Zones",
  "Components": [
    { "Type": "Box", "Name": "background", "Width": 800, "Height": 480, "Color": { "Red": 12, "Green": 32, "Blue": 44 } },
    { "Type": "TextArea", "Name": "title", "X": 32, "Y": 24, "Width": 400, "Height": 41, "TextId": "ZonesTitle", "TextRotation": "0", "Color": { "Red": 245, "Green": 251, "Blue": 255 } },
    {
      "Type": "FlexButton", "Name": "backButton", "X": 592, "Y": 20, "Width": 176, "Height": 54,
      "ButtonTrigger": { "Type": "ClickButtonTrigger" },
      "ButtonStyles": [
        { "Type": "TextButtonStyle", "Y": 14, "TextId": "Back", "TextRotation": "0", "ColorReleased": { "Red": 245, "Green": 251, "Blue": 255 }, "ColorPressed": { "Red": 245, "Green": 251, "Blue": 255 } },
        { "Type": "BoxWithBorderButtonStyle", "Width": 176, "Height": 54, "LockToFlexButtonSize": true, "ColorReleased": { "Red": 25, "Green": 66, "Blue": 88 }, "ColorPressed": { "Red": 30, "Green": 110, "Blue": 134 } }
      ]
    },
    { "Type": "TextArea", "Name": "selectedText", "X": 32, "Y": 96, "Width": 736, "Height": 25, "Visible": false, "TextId": "ZoneSelected", "TextRotation": "0", "Color": { "Red": 107, "Green": 244, "Blue": 220 }, "Wildcard1": { "UseBuffer": true, "BufferSize": 24 } },
    {
      "Type": "ScrollableContainer", "Name": "zoneScroller", "X": 32, "Y": 136, "Width": 736, "Height": 320,
      "VerticalScrollEnabled": true,
      "ScrollbarsVisible": true, "ScrollbarsVisibleOnPressed": true, "ScrollbarsAlpha": 255, "ScrollbarsColor": { "Red": 166, "Green": 198, "Blue": 214 },
      "Components": [
        {
          "Type": "ListLayout", "Name": "zoneList", "Width": 720, "Height": 560, "Direction": "South",
          "Components": [
            { "Type": "CustomContainerInstance", "Name": "poolCard", "Width": 720, "Height": 80, "CustomContainerDefinitionName": "ZoneCard" },
            { "Type": "CustomContainerInstance", "Name": "spaCard", "Y": 80, "Width": 720, "Height": 80, "CustomContainerDefinitionName": "ZoneCard" },
            { "Type": "CustomContainerInstance", "Name": "kidsPoolCard", "Y": 160, "Width": 720, "Height": 80, "CustomContainerDefinitionName": "ZoneCard" },
            { "Type": "CustomContainerInstance", "Name": "hotTubCard", "Y": 240, "Width": 720, "Height": 80, "CustomContainerDefinitionName": "ZoneCard" },
            { "Type": "CustomContainerInstance", "Name": "saunaCard", "Y": 320, "Width": 720, "Height": 80, "CustomContainerDefinitionName": "ZoneCard" },
            { "Type": "CustomContainerInstance", "Name": "steamRoomCard", "Y": 400, "Width": 720, "Height": 80, "CustomContainerDefinitionName": "ZoneCard" },
            { "Type": "CustomContainerInstance", "Name": "coldPlungeCard", "Y": 480, "Width": 720, "Height": 80, "CustomContainerDefinitionName": "ZoneCard" }
          ]
        }
      ]
    }
  ],
  "CustomActions": [
    { "Name": "selectZone", "HasValue": true, "ValueType": "Model::Zone" }
  ],
  "Interactions": [
    { "InteractionName": "BackToMain", "Trigger": { "Type": "TriggerClicked", "TriggerComponent": "backButton" }, "Action": { "Type": "ActionGotoScreen", "ScreenTransitionType": "ScreenTransitionNone", "ActionComponent": "Main" } },
    { "InteractionName": "SelectPool", "Trigger": { "Type": "TriggerCustom", "TriggerComponent": "poolCard", "TriggerCustomTypeName": "ZoneCard Clicked happens" }, "Action": { "Type": "ActionCustom2", "ActionComponent": "Zones", "ActionCustomTypeName": "Call Zones selectZone", "ParameterValue": "static_cast<Model::Zone>(value)" } },
    { "InteractionName": "SelectSpa", "Trigger": { "Type": "TriggerCustom", "TriggerComponent": "spaCard", "TriggerCustomTypeName": "ZoneCard Clicked happens" }, "Action": { "Type": "ActionCustom2", "ActionComponent": "Zones", "ActionCustomTypeName": "Call Zones selectZone", "ParameterValue": "static_cast<Model::Zone>(value)" } },
    { "InteractionName": "SelectKidsPool", "Trigger": { "Type": "TriggerCustom", "TriggerComponent": "kidsPoolCard", "TriggerCustomTypeName": "ZoneCard Clicked happens" }, "Action": { "Type": "ActionCustom2", "ActionComponent": "Zones", "ActionCustomTypeName": "Call Zones selectZone", "ParameterValue": "static_cast<Model::Zone>(value)" } },
    { "InteractionName": "SelectHotTub", "Trigger": { "Type": "TriggerCustom", "TriggerComponent": "hotTubCard", "TriggerCustomTypeName": "ZoneCard Clicked happens" }, "Action": { "Type": "ActionCustom2", "ActionComponent": "Zones", "ActionCustomTypeName": "Call Zones selectZone", "ParameterValue": "static_cast<Model::Zone>(value)" } },
    { "InteractionName": "SelectSauna", "Trigger": { "Type": "TriggerCustom", "TriggerComponent": "saunaCard", "TriggerCustomTypeName": "ZoneCard Clicked happens" }, "Action": { "Type": "ActionCustom2", "ActionComponent": "Zones", "ActionCustomTypeName": "Call Zones selectZone", "ParameterValue": "static_cast<Model::Zone>(value)" } },
    { "InteractionName": "SelectSteamRoom", "Trigger": { "Type": "TriggerCustom", "TriggerComponent": "steamRoomCard", "TriggerCustomTypeName": "ZoneCard Clicked happens" }, "Action": { "Type": "ActionCustom2", "ActionComponent": "Zones", "ActionCustomTypeName": "Call Zones selectZone", "ParameterValue": "static_cast<Model::Zone>(value)" } },
    { "InteractionName": "SelectColdPlunge", "Trigger": { "Type": "TriggerCustom", "TriggerComponent": "coldPlungeCard", "TriggerCustomTypeName": "ZoneCard Clicked happens" }, "Action": { "Type": "ActionCustom2", "ActionComponent": "Zones", "ActionCustomTypeName": "Call Zones selectZone", "ParameterValue": "static_cast<Model::Zone>(value)" } }
  ]
}
```

On the Main screen, add a button to `Components` and an interaction to `Interactions`:

```json
{
  "Type": "FlexButton", "Name": "zonesButton", "X": 32, "Y": 360, "Width": 144, "Height": 64,
  "ButtonTrigger": { "Type": "ClickButtonTrigger" },
  "ButtonStyles": [
    { "Type": "TextButtonStyle", "Y": 19, "TextId": "ZonesButton", "TextRotation": "0", "ColorReleased": { "Red": 245, "Green": 251, "Blue": 255 }, "ColorPressed": { "Red": 245, "Green": 251, "Blue": 255 } },
    { "Type": "BoxWithBorderButtonStyle", "Width": 144, "Height": 64, "LockToFlexButtonSize": true, "ColorReleased": { "Red": 25, "Green": 66, "Blue": 88 }, "ColorPressed": { "Red": 30, "Green": 110, "Blue": 134 } }
  ]
}
```

```json
{ "InteractionName": "OpenZones", "Trigger": { "Type": "TriggerClicked", "TriggerComponent": "zonesButton" }, "Action": { "Type": "ActionGotoScreen", "ScreenTransitionType": "ScreenTransitionNone", "ActionComponent": "Zones" } }
```

Notes:

- **Which card was clicked.** Each card emits `Clicked` with its own index. Each instance still needs one interaction, because an interaction has one `TriggerComponent`, but all seven are the same: call the screen's custom action `selectZone` with `static_cast<Model::Zone>(value)`, where `value` is the emitted index. The custom action generates one virtual function, `selectZone(Model::Zone value)`, in `ZonesViewBase`, so the View handles every card in one place. `ParameterValue` is a C++ expression, and `ZonesViewBase` sees the `Model` through the Presenter header.
- **Alternatives.** A trigger without a value needs a different `ParameterValue` per card, such as `Model::Spa`, which must then match the card's position in the list. An `ActionCustom` per card needs a differently named function for each card. Setting the trigger callbacks in user code is possible, but Designer then shows no interactions.
- **ActionCustom2** calls a custom action declared in a screen's or container's `CustomActions`. `ActionCustomTypeName` is `Call <screen or container> <action>`. For a screen action, `ActionComponent` is the screen itself. For a container action, it is the instance: `{ "Type": "ActionCustom2", "ActionComponent": "poolCard", "ActionCustomTypeName": "Call ZoneCard setSelected", "ParameterValue": "true" }` generates `poolCard.setSelected(true);`. Several interactions on the same trigger and component run one after the other in one generated handler, and each can use the trigger's `value`.
- **ScrollableContainer** properties have schema defaults that turn features off. Set `VerticalScrollEnabled` to `true`, or the container does not scroll. `ScrollbarsAlpha` defaults to 0, which makes the scroll bar invisible. `ScrollbarsVisible` shows the bar permanently, a hint that there is more to see.
- **Scrolling and clicks.** A drag inside the container scrolls it and cancels the press on the card under the finger, so a drag never clicks a card. After scrolling, a tap reaches the card under the finger, with no coordinate conversion in user code.
- **ListLayout** positions its children itself, one below the other with `Direction` `South`, and grows to fit them. The `X` and `Y` of the instances are only for Designer. The scrollable area is the size of the layout: 7 × 80 = 560.
- **Room for the scroll bar.** The scroll bar is drawn inside the right edge of the `ScrollableContainer`, on top of its content. The container is 736 wide and the cards 720, so the bar does not cover the values.
- **Order.** The View gives each card its zone and index from its `cards` array (section 7), so a card always emits the zone it shows. The `ListLayout` order only decides where each zone appears on screen.

Run `tgfx check`, then `tgfx generate`. Generation creates the user-code files `gui/include/gui/containers/ZoneCard.hpp`, `gui/src/containers/ZoneCard.cpp` and the `zones_screen` View and Presenter files. Edit them as below.

## 4. Model

Add the zones to the `Model` class from basic-app.

`gui/include/gui/model/Model.hpp`: add to the public section, and add the array to the private section.

```cpp
// Each zone's index is emitted by its card in the Zones screen.
enum Zone { Pool, Spa, KidsPool, HotTub, Sauna, SteamRoom, ColdPlunge, NUMBER_OF_ZONES };
// Temperature of a zone in tenths of a degree Celsius.
int16_t getZoneTemperature(Zone zone) const { return zone == Pool ? measured : zoneTemperature[zone]; }
```

```cpp
int16_t zoneTemperature[NUMBER_OF_ZONES];
```

`gui/src/model/Model.cpp`: fill the array in the constructor.

```cpp
Model::Model()
    : modelListener(0), measured(264), target(280), unit(Celsius)
{
    // Simulated readings. The pool uses the measured value from basic-app.
    const int16_t simulated[NUMBER_OF_ZONES] = { 0, 340, 300, 385, 800, 450, 80 };
    for (int zone = 0; zone < NUMBER_OF_ZONES; zone++)
    {
        zoneTemperature[zone] = simulated[zone];
    }
}
```

The readings are simulated, like the measured value in basic-app. Say so when you report the result.

## 5. Custom container code

The generated `ZoneCardBase` has the members `cardButton`, `selectedMarker`, `nameText` and `valueText`, the wildcard buffer `valueTextBuffer` and `VALUETEXT_SIZE`, the custom action `virtual void setSelected(bool value)` with the code from the interaction, the `ActionCustom` function `virtual void cardClicked()` and the emitter `emitClickedCallback(int value)`. Add a setter and the index to the user class.

`gui/include/gui/containers/ZoneCard.hpp`: include the Model, add the setter to the public section, and replace the empty `protected:` section with the override and the index.

```cpp
#include <gui/model/Model.hpp>
```

```cpp
void setZone(int zoneIndex, touchgfx::TypedTextId name, int16_t tenthsCelsius, Model::Unit unit);
```

```cpp
protected:
    void cardClicked() override;

private:
    int index;
```

`gui/src/containers/ZoneCard.cpp`:

```cpp
#include <gui/containers/ZoneCard.hpp>
#include <gui/common/Temperature.hpp>

ZoneCard::ZoneCard()
    : index(0)
{

}

void ZoneCard::initialize()
{
    ZoneCardBase::initialize();
}

void ZoneCard::setZone(int zoneIndex, touchgfx::TypedTextId name, int16_t tenthsCelsius, Model::Unit unit)
{
    index = zoneIndex;
    nameText.setTypedText(touchgfx::TypedText(name));
    formatTemperature(valueTextBuffer, VALUETEXT_SIZE, tenthsCelsius, unit);
    invalidate();
}

void ZoneCard::cardClicked()
{
    emitClickedCallback(index);
}
```

`setZone` invalidates the whole card. The screen only calls `setZone` and `setSelected` and receives the index, so it does not depend on the widgets inside the card.

## 6. Presenter

`gui/include/gui/zones_screen/ZonesPresenter.hpp`: add to the public section.

```cpp
const Model& getModel() const { return *model; }
```

## 7. View

`ZonesViewBase` declares the custom action as `virtual void selectZone(Model::Zone value)`, and the card instances as members of type `ZoneCard`.

`gui/include/gui/zones_screen/ZonesView.hpp`:

```cpp
#ifndef ZONESVIEW_HPP
#define ZONESVIEW_HPP

#include <gui_generated/zones_screen/ZonesViewBase.hpp>
#include <gui/zones_screen/ZonesPresenter.hpp>

class ZonesView : public ZonesViewBase
{
public:
    ZonesView();
    virtual ~ZonesView() {}
    virtual void setupScreen();
    virtual void tearDownScreen();
    virtual void selectZone(Model::Zone value);

private:
    ZoneCard* cards[Model::NUMBER_OF_ZONES];
    int16_t selectedZone;
};

#endif // ZONESVIEW_HPP
```

`gui/src/zones_screen/ZonesView.cpp`:

```cpp
#include <gui/zones_screen/ZonesView.hpp>
#include <gui/common/Temperature.hpp>
#include <texts/TextKeysAndLanguages.hpp>

namespace
{
const TypedTextId ZONE_NAMES[Model::NUMBER_OF_ZONES] = {
    T_ZONEPOOL, T_ZONESPA, T_ZONEKIDSPOOL, T_ZONEHOTTUB, T_ZONESAUNA, T_ZONESTEAMROOM, T_ZONECOLDPLUNGE
};
}

ZonesView::ZonesView()
    : selectedZone(-1)
{
    cards[Model::Pool] = &poolCard;
    cards[Model::Spa] = &spaCard;
    cards[Model::KidsPool] = &kidsPoolCard;
    cards[Model::HotTub] = &hotTubCard;
    cards[Model::Sauna] = &saunaCard;
    cards[Model::SteamRoom] = &steamRoomCard;
    cards[Model::ColdPlunge] = &coldPlungeCard;
}

void ZonesView::setupScreen()
{
    ZonesViewBase::setupScreen();
    const Model& model = presenter->getModel();
    for (int zone = 0; zone < Model::NUMBER_OF_ZONES; zone++)
    {
        cards[zone]->setZone(zone, ZONE_NAMES[zone], model.getZoneTemperature(static_cast<Model::Zone>(zone)), model.getUnit());
    }
}

void ZonesView::tearDownScreen()
{
    ZonesViewBase::tearDownScreen();
}

void ZonesView::selectZone(Model::Zone value)
{
    if (selectedZone >= 0)
    {
        cards[selectedZone]->setSelected(false);
    }
    selectedZone = value;
    cards[selectedZone]->setSelected(true);

    const Model& model = presenter->getModel();
    Unicode::UnicodeChar temperature[12];
    formatTemperature(temperature, 12, model.getZoneTemperature(value), model.getUnit());
    Unicode::snprintf(selectedTextBuffer, SELECTEDTEXT_SIZE, "%s, %s", TypedText(ZONE_NAMES[value]).getText(), temperature);
    selectedText.setVisible(true);
    selectedText.invalidate();
}
```

Notes:

- **Text IDs** in code are `T_` followed by the `Id` in upper case: `ZoneKidsPool` becomes `T_ZONEKIDSPOOL`. They are declared in `texts/TextKeysAndLanguages.hpp`, which the generated headers do not include.
- **One loop, not seven copies.** The array of card pointers, indexed by `Model::Zone`, lets the View set every card, give it its index, and move the selection without naming the cards again.
- `TypedText(id).getText()` returns the translation in the current language as a `UnicodeChar` string, which is what `%s` in `Unicode::snprintf` expects.
- `selectedZone` is a View member, so the selection is cleared every time the screen is entered.

## 8. Check it

Run `tgfx check`, `tgfx generate` and `tgfx compile --simulator`, then run this session with the `simulator-cli` skill. The list starts at y = 136, and card `n` from the top of the visible area has its center at y = 172 + 80 × n.

```
click zonesButton
settle
frame zones.png
press 400 252
tick
frame pressed.png
release
tick
frame spa.png
click hotTubCard.cardButton
frame hot_tub.png
press 400 332
tick
press 400 252
tick
press 400 172
tick
press 400 92
tick
release
tick 10
frame scrolled.png
press 400 412
release
frame cold_plunge.png
click backButton
settle
frame main.png
click settingsButton
settle
click fahrenheitButton
click backButton
settle
click zonesButton
settle
frame zones_f.png
quit
```

- The ready line lists `"screens":["Main","Settings","Zones"]`.
- `zones` shows Pool 26.4 C, Spa 34.0 C, Kids pool 30.0 C and Hot tub 38.5 C, a scroll bar at the right, and no "Selected" line.
- `pressed` shows the Spa card in the pressed color, with no marker.
- `spa` marks Spa and shows "Selected: Spa, 34.0 C". In `hot_tub`, the mark has moved to Hot tub.
- `scrolled` shows Hot tub to Cold plunge (Sauna 80.0 C, Steam room 45.0 C, Cold plunge 8.0 C), with the scroll bar at the bottom. The drag started on Kids pool but selected nothing: Hot tub is still marked and still in the "Selected" line.
- `cold_plunge` marks Cold plunge, Hot tub is no longer marked, and it shows "Selected: Cold plunge, 8.0 C".
- `main` is the main screen with the Zones button.
- `zones_f`, after choosing Fahrenheit in Settings, shows Pool 79.5 F, Spa 93.2 F and Hot tub 101.3 F, and has no selection.

## Further reading

- [Custom containers](../../../../docs/development/ui-development/touchgfx-engine-features/custom-containers.md)
- [Custom triggers and actions](../../../../docs/development/ui-development/touchgfx-engine-features/custom-triggers-and-actions.md)
- [ListLayout](../../../../docs/development/ui-development/ui-components/containers/list-layout.md)
- [ScrollableContainer](../../../../docs/development/ui-development/ui-components/containers/scrollable-container.md)
