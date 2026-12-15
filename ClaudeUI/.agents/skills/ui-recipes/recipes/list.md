# Scrollable list with custom container items

This recipe extends [basic-app.md](basic-app.md). A **History** button on the main screen opens a History screen. It lists 24 simulated hourly water temperature readings from the Model in a vertical ScrollList. Each row is a custom container with a time and a value. Tapping a row marks it and shows it above the list. A **Back** button returns to the main screen.

**Contents:** 1. Texts and typographies · 2. Custom container · 3. Screens · 4. Model · 5. Custom container code · 6. Presenter · 7. View · 8. Check it.

The recipe covers:

- a custom container definition used as the item template of a ScrollList;
- the ScrollList properties: number of items, item size and margin, snapping and acceleration;
- the generated update-item function that fills each visible row;
- a setter in the custom container's user code;
- item selection with a callback, and redrawing the rows that changed;
- limiting how far a non-circular list can scroll.

Apply basic-app first. The coordinates are for 800 × 480.

## 1. Texts and typographies

Add these texts to `assets/texts/texts.xml` (see the `editing-texts` skill):

```xml
<Text Id="HistoryButton" Alignment="Center" TypographyId="Default"><Translation Language="GB">History</Translation></Text>
<Text Id="HistoryTitle" Alignment="Left" TypographyId="Heading"><Translation Language="GB">History</Translation></Text>
<Text Id="Selected" Alignment="Left" TypographyId="Default"><Translation Language="GB">Selected: &lt;value&gt;</Translation></Text>
<Text Id="ValueLeft" Alignment="Left" TypographyId="Default"><Translation Language="GB">&lt;value&gt;</Translation></Text>
<Text Id="ValueRight" Alignment="Right" TypographyId="Default"><Translation Language="GB">&lt;value&gt;</Translation></Text>
```

The code writes times such as `14:00` and the text `14:00, 29.2 C` into wildcards, so add `,` and `:` to the wildcard characters of the `Default` typography:

```xml
<Typography Id="Default" Font="verdana.ttf" Size="21" Bpp="4" IsVector="no" Direction="LTR" FallbackCharacter="?" WildcardCharacterRanges="0-9" WildcardCharacters=" .,:-CF" />
```

Alignment belongs to the text, not to the TextArea. A left-aligned and a right-aligned wildcard therefore need two texts, `ValueLeft` and `ValueRight`.

## 2. Custom container

Add the item template to `Application.CustomContainerDefinitions`. A definition has a `Name`, a size and `Components`, but no `Type`.

```json
{
  "Name": "ReadingItem",
  "Width": 736,
  "Height": 55,
  "Components": [
    { "Type": "Box", "Name": "background", "Width": 736, "Height": 55, "Color": { "Red": 20, "Green": 50, "Blue": 66 } },
    { "Type": "Box", "Name": "selectedMarker", "Width": 8, "Height": 55, "Visible": false, "Color": { "Red": 66, "Green": 226, "Blue": 200 } },
    { "Type": "TextArea", "Name": "timeText", "X": 24, "Y": 15, "Width": 200, "Height": 25, "TextId": "ValueLeft", "TextRotation": "0", "Color": { "Red": 166, "Green": 198, "Blue": 214 }, "Wildcard1": { "UseBuffer": true, "BufferSize": 6 } },
    { "Type": "TextArea", "Name": "valueText", "X": 424, "Y": 15, "Width": 288, "Height": 25, "TextId": "ValueRight", "TextRotation": "0", "Color": { "Red": 245, "Green": 251, "Blue": 255 }, "Wildcard1": { "UseBuffer": true, "BufferSize": 12 } }
  ]
}
```

- To center a text vertically in a row, make the TextArea one line high (25 for verdana 21) and compute `Y` as in "Placing text" in the `edit-touchgfx-file` skill: (55 − 16) / 2 − (21 − 16) = 14.5, so 14 or 15; the recipe uses 15.
- The ScrollList resizes each row to its own width, so give the container the same `Width` as the list.

## 3. Screens

Add this screen to `Application.Screens`:

```json
{
  "Name": "History",
  "Components": [
    { "Type": "Box", "Name": "background", "Width": 800, "Height": 480, "Color": { "Red": 12, "Green": 32, "Blue": 44 } },
    { "Type": "TextArea", "Name": "title", "X": 32, "Y": 24, "Width": 400, "Height": 41, "TextId": "HistoryTitle", "TextRotation": "0", "Color": { "Red": 245, "Green": 251, "Blue": 255 } },
    {
      "Type": "FlexButton", "Name": "backButton", "X": 592, "Y": 20, "Width": 176, "Height": 54,
      "ButtonTrigger": { "Type": "ClickButtonTrigger" },
      "ButtonStyles": [
        { "Type": "TextButtonStyle", "Y": 14, "TextId": "Back", "TextRotation": "0", "ColorReleased": { "Red": 245, "Green": 251, "Blue": 255 }, "ColorPressed": { "Red": 245, "Green": 251, "Blue": 255 } },
        { "Type": "BoxWithBorderButtonStyle", "Width": 176, "Height": 54, "LockToFlexButtonSize": true, "ColorReleased": { "Red": 25, "Green": 66, "Blue": 88 }, "ColorPressed": { "Red": 30, "Green": 110, "Blue": 134 } }
      ]
    },
    { "Type": "TextArea", "Name": "selectedText", "X": 32, "Y": 96, "Width": 736, "Height": 25, "Visible": false, "TextId": "Selected", "TextRotation": "0", "Color": { "Red": 107, "Green": 244, "Blue": 220 }, "Wildcard1": { "UseBuffer": true, "BufferSize": 20 } },
    {
      "Type": "ScrollList", "Name": "scrollList", "X": 32, "Y": 140, "Width": 736, "Height": 305,
      "ItemTemplateName": "ReadingItem", "NumberofItems": 24, "ItemMargin": 3,
      "Snapping": true,
      "Easing": "Cubic", "EasingOption": "Out", "SwipeAcceleration": 1.0, "DragAcceleration": 1.0
    }
  ],
  "Interactions": [
    { "InteractionName": "BackToMain", "Trigger": { "Type": "TriggerClicked", "TriggerComponent": "backButton" }, "Action": { "Type": "ActionGotoScreen", "ScreenTransitionType": "ScreenTransitionNone", "ActionComponent": "Main" } }
  ]
}
```

On the Main screen, add a button to `Components` and an interaction to `Interactions`:

```json
{
  "Type": "FlexButton", "Name": "historyButton", "X": 624, "Y": 360, "Width": 144, "Height": 64,
  "ButtonTrigger": { "Type": "ClickButtonTrigger" },
  "ButtonStyles": [
    { "Type": "TextButtonStyle", "Y": 19, "TextId": "HistoryButton", "TextRotation": "0", "ColorReleased": { "Red": 245, "Green": 251, "Blue": 255 }, "ColorPressed": { "Red": 245, "Green": 251, "Blue": 255 } },
    { "Type": "BoxWithBorderButtonStyle", "Width": 144, "Height": 64, "LockToFlexButtonSize": true, "ColorReleased": { "Red": 25, "Green": 66, "Blue": 88 }, "ColorPressed": { "Red": 30, "Green": 110, "Blue": 134 } }
  ]
}
```

```json
{ "InteractionName": "OpenHistory", "Trigger": { "Type": "TriggerClicked", "TriggerComponent": "historyButton" }, "Action": { "Type": "ActionGotoScreen", "ScreenTransitionType": "ScreenTransitionNone", "ActionComponent": "History" } }
```

Notes:

- **Item size.** `ItemMargin` is added above and below every row, so the distance between rows is `Height + 2 × ItemMargin`, here 55 + 6 = 61. Make the list `Height` a multiple of it to show whole rows: 305 shows 5.
- **Rows are reused.** Generation creates only enough `ReadingItem` objects to fill the list plus two (`DrawableListItems<ReadingItem, 7>` in `HistoryViewBase`), not one per item. Keep per-item state, such as the selection, outside the container, and set everything in the update function every time.
- **NumberofItems** is only the initial count. The code below sets the real count from the Model.
- **Snapping** `true` makes the list stop with a whole row at the top.
- The list is vertical and not circular by default. `"IsHorizontal": true` and `"IsCircular": true` change that; this recipe does not use them.
- **SwipeAcceleration** and **DragAcceleration** have a schema default of 0, so set them. The generated code multiplies them by 10: 1.0 gives `setSwipeAcceleration(10)` and `setDragAcceleration(10)`, the framework defaults.
- **Easing** and **EasingOption** together give the animation that ends a swipe, here `cubicEaseOut`.
- A ScrollList does not emit Designer triggers. Item taps are handled in user code (section 7).

Run `tgfx check`, then `tgfx generate`. Generation creates the user-code files `gui/include/gui/containers/ReadingItem.hpp`, `gui/src/containers/ReadingItem.cpp` and the `history_screen` View and Presenter files. Edit them as below.

## 4. Model

Add the log to the `Model` class from basic-app.

`gui/include/gui/model/Model.hpp`: add to the public section, and add the array to the private section.

```cpp
static const int16_t HISTORY_SIZE = 24;
int16_t getHistorySize() const { return HISTORY_SIZE; }
// Reading at the given hour (0-23), in tenths of a degree Celsius.
int16_t getHistoryReading(int16_t hour) const { return history[hour]; }
```

```cpp
int16_t history[HISTORY_SIZE];
```

`gui/src/model/Model.cpp`: fill the log in the constructor.

```cpp
Model::Model()
    : modelListener(0), measured(264), target(280), unit(Celsius)
{
    // Simulated log: warmest at 14:00.
    for (int16_t hour = 0; hour < HISTORY_SIZE; hour++)
    {
        const int16_t hoursFromPeak = hour < 14 ? 14 - hour : hour - 14;
        history[hour] = 292 - hoursFromPeak * 3;
    }
}
```

The readings are simulated, like the measured value in basic-app. Say so when you report the result.

## 5. Custom container code

The generated `ReadingItemBase` has the members `timeText`, `valueText` and `selectedMarker`, and the wildcard buffers `timeTextBuffer`, `TIMETEXT_SIZE`, `valueTextBuffer` and `VALUETEXT_SIZE`. Add setters to the user class.

`gui/include/gui/containers/ReadingItem.hpp`: include the Model and add to the public section.

```cpp
#include <gui/model/Model.hpp>
```

```cpp
void setReading(int16_t hour, int16_t tenthsCelsius, Model::Unit unit);
void setSelected(bool selected);
```

`gui/src/containers/ReadingItem.cpp`:

```cpp
#include <gui/containers/ReadingItem.hpp>
#include <gui/common/Temperature.hpp>

ReadingItem::ReadingItem()
{

}

void ReadingItem::initialize()
{
    ReadingItemBase::initialize();
}

void ReadingItem::setReading(int16_t hour, int16_t tenthsCelsius, Model::Unit unit)
{
    touchgfx::Unicode::snprintf(timeTextBuffer, TIMETEXT_SIZE, "%02d:00", static_cast<int>(hour));
    formatTemperature(valueTextBuffer, VALUETEXT_SIZE, tenthsCelsius, unit);
    timeText.invalidate();
    valueText.invalidate();
}

void ReadingItem::setSelected(bool selected)
{
    if (selectedMarker.isVisible() != selected)
    {
        selectedMarker.setVisible(selected);
        selectedMarker.invalidate();
    }
}
```

The setters set the whole state of the row every time, because rows are reused, but invalidate only the widgets they change: selecting a row redraws its 8 px marker, not the row. The list redraws rows while it scrolls, but not when the code changes a row that is standing still. `invalidate()` also redraws a widget that was just hidden.

## 6. Presenter

`gui/include/gui/history_screen/HistoryPresenter.hpp`: add to the public section.

```cpp
const Model& getModel() const { return *model; }
```

## 7. View

`HistoryViewBase` declares the update function. Its name is the ScrollList name followed by `UpdateItem`, and its item type is the template container:

```cpp
virtual void scrollListUpdateItem(ReadingItem& item, int16_t itemIndex)
```

`gui/include/gui/history_screen/HistoryView.hpp`:

```cpp
#ifndef HISTORYVIEW_HPP
#define HISTORYVIEW_HPP

#include <gui_generated/history_screen/HistoryViewBase.hpp>
#include <gui/history_screen/HistoryPresenter.hpp>

class HistoryView : public HistoryViewBase
{
public:
    HistoryView();
    virtual ~HistoryView() {}
    virtual void setupScreen();
    virtual void tearDownScreen();
    void scrollListUpdateItem(ReadingItem& item, int16_t itemIndex) override;

private:
    void itemSelected(int16_t itemIndex);

    touchgfx::Callback<HistoryView, int16_t> itemSelectedCallback;
    int16_t selectedItem;
};

#endif // HISTORYVIEW_HPP
```

`gui/src/history_screen/HistoryView.cpp`:

```cpp
#include <gui/history_screen/HistoryView.hpp>
#include <gui/common/Temperature.hpp>

HistoryView::HistoryView()
    : itemSelectedCallback(this, &HistoryView::itemSelected), selectedItem(-1)
{

}

void HistoryView::setupScreen()
{
    HistoryViewBase::setupScreen();
    scrollList.setNumberOfItems(presenter->getModel().getHistorySize());
    scrollList.setWindowSize(5);
    scrollList.setItemSelectedCallback(itemSelectedCallback);
}

void HistoryView::tearDownScreen()
{
    HistoryViewBase::tearDownScreen();
}

void HistoryView::scrollListUpdateItem(ReadingItem& item, int16_t itemIndex)
{
    const Model& model = presenter->getModel();
    item.setReading(itemIndex, model.getHistoryReading(itemIndex), model.getUnit());
    item.setSelected(itemIndex == selectedItem);
}

void HistoryView::itemSelected(int16_t itemIndex)
{
    if (scrollList.getIsScrolling())
    {
        return; // Release after a drag that could not move the list, not a tap.
    }
    const int16_t previous = selectedItem;
    selectedItem = itemIndex;
    // itemChanged() calls scrollListUpdateItem() for the drawables that currently show the item.
    if (previous >= 0)
    {
        scrollList.itemChanged(previous);
    }
    scrollList.itemChanged(selectedItem);

    const Model& model = presenter->getModel();
    Unicode::UnicodeChar value[12];
    formatTemperature(value, 12, model.getHistoryReading(itemIndex), model.getUnit());
    Unicode::snprintf(selectedTextBuffer, SELECTEDTEXT_SIZE, "%02d:00, %s", static_cast<int>(itemIndex), value);
    selectedText.setVisible(true);
    selectedText.invalidate();
}
```

Notes:

- **Window size.** Without `setWindowSize`, a non-circular ScrollList can scroll until only the last row is left at the top, with empty space below it. `setWindowSize(5)` stops it when the last row reaches the bottom. Use the number of rows that fit in the list.
- **Selection callback.** `setItemSelectedCallback` reports the item index of a tapped row, not its position on screen. It is not called when a drag scrolls the list. It is called when a drag cannot move the list because it is already at the end, so ignore it while `getIsScrolling()` is true.
- **itemChanged** only calls the update function. Redrawing is up to the setters, which is why they call `invalidate()` on what they change.
- `selectedItem` is a View member, so the selection is cleared every time the screen is entered.
- `%s` in `Unicode::snprintf` takes a `UnicodeChar` string, as noted in basic-app.

## 8. Check it

Run `tgfx check`, `tgfx generate` and `tgfx compile --simulator`, then run this session with the `simulator-cli` skill. The row centers are at y = 171 + 61 × row on screen.

```
click historyButton
settle
frame history.png
press 400 293
release
frame selected.png
press 400 415
release
frame selected2.png
press 400 420
tick
press 400 330
tick
press 400 240
tick
press 400 150
tick
release
tick 40
frame scrolled.png
press 400 420
tick
press 400 330
tick
press 400 240
tick
press 400 150
tick
release
tick 40
frame end.png
press 400 420
tick
press 400 330
tick
press 400 240
tick
press 400 150
tick
release
tick 40
frame end_again.png
press 400 415
release
frame end_selected.png
click backButton
settle
frame main.png
click settingsButton
settle
click fahrenheitButton
click backButton
settle
click historyButton
settle
frame history_f.png
quit
```

- The ready line lists `"screens":["Main","Settings","History"]`.
- `history` shows rows 00:00 (25.0 C) to 04:00 (26.2 C), with the texts centered vertically, and no "Selected" line.
- `selected` marks 02:00 and shows "Selected: 02:00, 25.6 C". In `selected2`, the mark has moved to 04:00.
- `scrolled` starts at 14:00 (29.2 C). `end` shows 19:00 to 23:00 with no empty space below, and still says "Selected: 04:00, 26.2 C".
- `end_again` has the same `crc32` as `end`; the drag at the end selected nothing.
- `end_selected` marks 23:00 and shows "Selected: 23:00, 26.5 C".
- `history_f`, after choosing Fahrenheit in Settings, shows 00:00 as 77.0 F and has no selection.

## Further reading

- [ScrollList](../../../../docs/development/ui-development/ui-components/containers/scroll-list.md)
- [ListLayout](../../../../docs/development/ui-development/ui-components/containers/list-layout.md)
- [ScrollableContainer](../../../../docs/development/ui-development/ui-components/containers/scrollable-container.md)
- [Custom containers](../../../../docs/development/ui-development/touchgfx-engine-features/custom-containers.md)
