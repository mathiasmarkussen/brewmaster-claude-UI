# Charts: several series on shared axes

A **Trends** screen shows the temperature of three rooms as lines on one chart. A button per room shows or hides its line, and a message replaces the chart when all lines are hidden. The readings are simulated and labeled as such.

**Contents:** 1. Texts and typographies · 2. Screen · 3. Model · 4. Presenter · 5. View code · 6. Check it.

The recipe covers:

- several `DynamicGraph` widgets drawn on top of each other with the same geometry and range, so they share one set of axes;
- a separate graph without lines for the grid and the axis labels, so the axes stay when series are hidden;
- showing and hiding series with toggle buttons and one screen custom action;
- an empty state when no series is shown;
- sampling in the Model with a history, forwarded by the Presenter, and integer data points without floats.

The coordinates are for 800 × 480. Scale them for other resolutions.

## 1. Texts and typographies

Add these to `assets/texts/texts.xml` (see the `editing-texts` skill). Axis labels are drawn through a text with a wildcard, so its typography needs the digits.

```xml
<Typography Id="Default" Font="verdana.ttf" Size="21" Bpp="4" IsVector="no" Direction="LTR" FallbackCharacter="?" />
<Typography Id="Heading" Font="verdanab.ttf" Size="34" Bpp="4" IsVector="no" Direction="LTR" FallbackCharacter="?" />
<Typography Id="Small" Font="verdana.ttf" Size="16" Bpp="4" IsVector="no" Direction="LTR" FallbackCharacter="?" WildcardCharacterRanges="0-9" WildcardCharacters="-" />

<Text Id="TrendsTitle" Alignment="Left" TypographyId="Heading"><Translation Language="GB">Room temperatures, °C</Translation></Text>
<Text Id="AxisValue" Alignment="Right" TypographyId="Small"><Translation Language="GB">&lt;value&gt;</Translation></Text>
<Text Id="Kitchen" Alignment="Center" TypographyId="Default"><Translation Language="GB">Kitchen</Translation></Text>
<Text Id="LivingRoom" Alignment="Center" TypographyId="Default"><Translation Language="GB">Living room</Translation></Text>
<Text Id="Bedroom" Alignment="Center" TypographyId="Default"><Translation Language="GB">Bedroom</Translation></Text>
<Text Id="NoSeries" Alignment="Center" TypographyId="Default"><Translation Language="GB">Select a room to show its temperature</Translation></Text>
<Text Id="SimulatedNote" Alignment="Left" TypographyId="Small"><Translation Language="GB">Simulated data, no sensors connected</Translation></Text>
```

## 2. Screen

Add this screen to `Application.Screens` (in a new project, rename the placeholder `Screen1` instead), and set `"StartupScreenName": "Trends"`.

```json
{
  "Name": "Trends",
  "Components": [
    { "Type": "Box", "Name": "background", "Width": 800, "Height": 480, "Color": { "Red": 12, "Green": 32, "Blue": 44 } },
    { "Type": "TextArea", "Name": "title", "X": 32, "Y": 24, "Width": 560, "Height": 41, "TextId": "TrendsTitle", "TextRotation": "0", "Color": { "Red": 245, "Green": 251, "Blue": 255 } },
    {
      "Type": "DynamicGraph", "Name": "axes", "X": 32, "Y": 90, "Width": 560, "Height": 330,
      "NumberOfValues": 60, "MinY": 15.0, "MaxY": 30.0, "Precision": "0.1", "GraphType": "GraphScroll",
      "LabelSizeLeft": 40, "PaddingTop": 10, "PaddingRight": 10, "PaddingBottom": 10,
      "GraphDrawers": [],
      "YAxisGrid": { "Type": "GraphGrid", "Color": { "Red": 37, "Green": 70, "Blue": 88 }, "Interval": 5.0, "LineWidth": 1 },
      "YAxisLabel": { "Type": "GraphLabel", "Interval": 5.0, "DecimalSeparator": "Point", "TextId": "AxisValue", "TextRotation": "0", "Position": "Left", "TextColor": { "Red": 166, "Green": 198, "Blue": 214 } }
    },
    {
      "Type": "DynamicGraph", "Name": "kitchenGraph", "X": 32, "Y": 90, "Width": 560, "Height": 330,
      "NumberOfValues": 60, "MinY": 15.0, "MaxY": 30.0, "Precision": "0.1", "GraphType": "GraphScroll",
      "LabelSizeLeft": 40, "PaddingTop": 10, "PaddingRight": 10, "PaddingBottom": 10,
      "GraphDrawers": [ { "Type": "LineDrawer", "LineWidth": 2, "FileNameImage": "", "Color": { "Red": 255, "Green": 170, "Blue": 60 } } ]
    },
    {
      "Type": "DynamicGraph", "Name": "livingGraph", "X": 32, "Y": 90, "Width": 560, "Height": 330,
      "NumberOfValues": 60, "MinY": 15.0, "MaxY": 30.0, "Precision": "0.1", "GraphType": "GraphScroll",
      "LabelSizeLeft": 40, "PaddingTop": 10, "PaddingRight": 10, "PaddingBottom": 10,
      "GraphDrawers": [ { "Type": "LineDrawer", "LineWidth": 2, "FileNameImage": "", "Color": { "Red": 107, "Green": 244, "Blue": 220 } } ]
    },
    {
      "Type": "DynamicGraph", "Name": "bedroomGraph", "X": 32, "Y": 90, "Width": 560, "Height": 330,
      "NumberOfValues": 60, "MinY": 15.0, "MaxY": 30.0, "Precision": "0.1", "GraphType": "GraphScroll",
      "LabelSizeLeft": 40, "PaddingTop": 10, "PaddingRight": 10, "PaddingBottom": 10,
      "GraphDrawers": [ { "Type": "LineDrawer", "LineWidth": 2, "FileNameImage": "", "Color": { "Red": 190, "Green": 140, "Blue": 255 } } ]
    },
    { "Type": "TextArea", "Name": "noSeriesText", "X": 72, "Y": 240, "Width": 520, "Height": 25, "Visible": false, "TextId": "NoSeries", "TextRotation": "0", "Color": { "Red": 166, "Green": 198, "Blue": 214 } },
    { "Type": "TextArea", "Name": "simulatedNote", "X": 32, "Y": 440, "Width": 560, "Height": 19, "TextId": "SimulatedNote", "TextRotation": "0", "Color": { "Red": 166, "Green": 198, "Blue": 214 } },
    {
      "Type": "FlexButton", "Name": "kitchenToggle", "X": 616, "Y": 100, "Width": 160, "Height": 54,
      "ButtonTrigger": { "Type": "ToggleButtonTrigger", "InitalStatePressed": true },
      "ButtonStyles": [
        { "Type": "TextButtonStyle", "Y": 14, "TextId": "Kitchen", "TextRotation": "0", "ColorReleased": { "Red": 166, "Green": 198, "Blue": 214 }, "ColorPressed": { "Red": 245, "Green": 251, "Blue": 255 } },
        { "Type": "BoxWithBorderButtonStyle", "Width": 160, "Height": 54, "LockToFlexButtonSize": true, "BorderSize": 3, "ColorReleased": { "Red": 20, "Green": 50, "Blue": 66 }, "ColorPressed": { "Red": 25, "Green": 66, "Blue": 88 }, "ColorBorderReleased": { "Red": 37, "Green": 70, "Blue": 88 }, "ColorBorderPressed": { "Red": 255, "Green": 170, "Blue": 60 } }
      ]
    },
    {
      "Type": "FlexButton", "Name": "livingToggle", "X": 616, "Y": 170, "Width": 160, "Height": 54,
      "ButtonTrigger": { "Type": "ToggleButtonTrigger", "InitalStatePressed": true },
      "ButtonStyles": [
        { "Type": "TextButtonStyle", "Y": 14, "TextId": "LivingRoom", "TextRotation": "0", "ColorReleased": { "Red": 166, "Green": 198, "Blue": 214 }, "ColorPressed": { "Red": 245, "Green": 251, "Blue": 255 } },
        { "Type": "BoxWithBorderButtonStyle", "Width": 160, "Height": 54, "LockToFlexButtonSize": true, "BorderSize": 3, "ColorReleased": { "Red": 20, "Green": 50, "Blue": 66 }, "ColorPressed": { "Red": 25, "Green": 66, "Blue": 88 }, "ColorBorderReleased": { "Red": 37, "Green": 70, "Blue": 88 }, "ColorBorderPressed": { "Red": 107, "Green": 244, "Blue": 220 } }
      ]
    },
    {
      "Type": "FlexButton", "Name": "bedroomToggle", "X": 616, "Y": 240, "Width": 160, "Height": 54,
      "ButtonTrigger": { "Type": "ToggleButtonTrigger", "InitalStatePressed": true },
      "ButtonStyles": [
        { "Type": "TextButtonStyle", "Y": 14, "TextId": "Bedroom", "TextRotation": "0", "ColorReleased": { "Red": 166, "Green": 198, "Blue": 214 }, "ColorPressed": { "Red": 245, "Green": 251, "Blue": 255 } },
        { "Type": "BoxWithBorderButtonStyle", "Width": 160, "Height": 54, "LockToFlexButtonSize": true, "BorderSize": 3, "ColorReleased": { "Red": 20, "Green": 50, "Blue": 66 }, "ColorPressed": { "Red": 25, "Green": 66, "Blue": 88 }, "ColorBorderReleased": { "Red": 37, "Green": 70, "Blue": 88 }, "ColorBorderPressed": { "Red": 190, "Green": 140, "Blue": 255 } }
      ]
    }
  ],
  "CustomActions": [
    { "Name": "updateSeries" }
  ],
  "Interactions": [
    { "InteractionName": "KitchenToggled", "Trigger": { "Type": "TriggerClicked", "TriggerComponent": "kitchenToggle" }, "Action": { "Type": "ActionCustom2", "ActionComponent": "Trends", "ActionCustomTypeName": "Call Trends updateSeries" } },
    { "InteractionName": "LivingToggled", "Trigger": { "Type": "TriggerClicked", "TriggerComponent": "livingToggle" }, "Action": { "Type": "ActionCustom2", "ActionComponent": "Trends", "ActionCustomTypeName": "Call Trends updateSeries" } },
    { "InteractionName": "BedroomToggled", "Trigger": { "Type": "TriggerClicked", "TriggerComponent": "bedroomToggle" }, "Action": { "Type": "ActionCustom2", "ActionComponent": "Trends", "ActionCustomTypeName": "Call Trends updateSeries" } }
  ]
}
```

Notes:

- **Shared axes.** Each graph draws one series. Graphs with the same position, size, `MinY`, `MaxY`, `NumberOfValues`, label sizes and padding have the same plot area, so their lines line up. Graphs draw only their lines, grid and labels, and are transparent elsewhere. Change all of them together.
- **Axes graph.** `axes` has no drawers, only the grid and the labels, and is drawn first. The series graphs have no grid and no labels but the same `LabelSizeLeft`, so their plot area starts at the same place. Hiding a series therefore never hides the axes.
- **Label sizes.** `LabelSize*` reserves room for labels outside the plot area, even on a graph without labels. Padding is space inside the graph around the plot area.
- **One action for several buttons.** A screen custom action, `updateSeries`, is called by all three buttons through `ActionCustom2`, so the View overrides one function.
- **Toggle buttons.** `ToggleButtonTrigger` with `"InitalStatePressed": true` (note the spelling) starts pressed, so every series starts shown. The border in the series color shows which lines are on.
- **Y labels and grid lines** are placed at multiples of `Interval` counted from 0, not from `MinY`. With `MinY` 950, `MaxY` 1050 and `Interval` 30, the labels are 960, 990 and 1020, and neither end is labeled. Make `MinY` and `MaxY` multiples of `Interval`, as 15, 30 and 5 are here. The same applies to ranges set with `setGraphRangeY()`.
- **X axis.** `XAxisScale` and `XAxisOffset` do nothing unless `"MapDataPointIndexToCustomValue": true`; without it, `XAxisLabel` shows the sample index. With it, the generated code calls `setXAxisFactor()` and `setXAxisOffset()`, and a label shows `index × XAxisScale + XAxisOffset`. The `Interval` of `XAxisGrid` and `XAxisLabel` still counts samples, not the scaled unit: for a sample every 0.5 s (`XAxisScale` 0.5) and a line every 10 s, use `Interval` 20, not 10.
- **Other metrics.** To switch the chart to a metric with other units, call `setGraphRangeY(min, max)` on every graph, change the title, and clear the data with `clear()`.
- **`tgfx check` hints.** The check reports `large-software-rendering` (info) for each graph, because graphs are drawn in software and these cover about half the display. That is expected for a chart. Here they redraw only when a reading arrives, every 0.5 s; see "Redraw cost" below for a cheaper graph type.

## 3. Model

The Model samples the readings and keeps their history, so the data outlives the screen: leaving Trends and coming back shows the same lines. The readings are simulated; replace `Model::tick()` with the real sensor code. Merge these members into the existing `Model` class.

`gui/include/gui/model/Model.hpp`: add `#include <touchgfx/hal/Types.hpp>` for the integer types, and add these members after `modelListener`:

```cpp
public:
    static const uint8_t ROOM_COUNT = 3;
    static const uint8_t HISTORY_SIZE = 60; // As many points as the graphs hold

    uint8_t getHistoryLength() const { return historyLength; }

    // Temperature in tenths of a degree; age 0 is the newest reading
    int16_t getTemperature(uint8_t room, uint8_t age) const
    {
        return history[room][(newest + HISTORY_SIZE - age) % HISTORY_SIZE];
    }

protected:
    static const uint16_t TICKS_PER_SAMPLE = 30; // A reading every 0.5 s at 60 frames per second

    int16_t history[ROOM_COUNT][HISTORY_SIZE];
    uint8_t newest;
    uint8_t historyLength;
    uint16_t tickCount;
    uint16_t sample;
```

`gui/src/model/Model.cpp`:

```cpp
#include <gui/model/Model.hpp>
#include <gui/model/ModelListener.hpp>

namespace
{
// Simulated reading in tenths of a degree: a slow triangle wave of 3 degrees above a base temperature
int16_t simulated(int16_t baseTenths, uint16_t sample, uint16_t period)
{
    const uint16_t phase = sample % period;
    const uint16_t half = period / 2;
    const uint16_t rise = phase < half ? phase : period - phase;
    return baseTenths + 30 * rise / half;
}
} // namespace

Model::Model()
    : modelListener(0)
{
    // Assigned here, so the order of the members in Model.hpp does not matter
    newest = HISTORY_SIZE - 1;
    historyLength = 0;
    tickCount = 0;
    sample = 0;
}

void Model::tick()
{
    if (++tickCount < TICKS_PER_SAMPLE)
    {
        return;
    }
    tickCount = 0;
    sample++;
    newest = (newest + 1) % HISTORY_SIZE;
    history[0][newest] = simulated(210, sample, 24);
    history[1][newest] = simulated(195, sample, 40);
    history[2][newest] = simulated(170, sample, 60);
    if (historyLength < HISTORY_SIZE)
    {
        historyLength++;
    }
    if (modelListener)
    {
        modelListener->temperaturesUpdated();
    }
}
```

`gui/include/gui/model/ModelListener.hpp`: add to the public section.

```cpp
virtual void temperaturesUpdated() {}
```

## 4. Presenter

`gui/include/gui/trends_screen/TrendsPresenter.hpp`: add to the public section.

```cpp
virtual void temperaturesUpdated();

const Model& getModel() const { return *model; }
```

`gui/src/trends_screen/TrendsPresenter.cpp`: add. It must be in the `.cpp` file, because `TrendsView` is not complete in the Presenter's header.

```cpp
void TrendsPresenter::temperaturesUpdated()
{
    view.addLatestTemperatures();
}
```

## 5. View code

`TrendsViewBase` declares the graphs as `touchgfx::GraphScroll<60>`, the toggles as FlexButtons, and the custom action as `virtual void updateSeries()`.

`gui/include/gui/trends_screen/TrendsView.hpp`:

```cpp
#ifndef TRENDSVIEW_HPP
#define TRENDSVIEW_HPP

#include <gui_generated/trends_screen/TrendsViewBase.hpp>
#include <gui/trends_screen/TrendsPresenter.hpp>

class TrendsView : public TrendsViewBase
{
public:
    TrendsView();
    virtual ~TrendsView() {}
    virtual void setupScreen();
    virtual void tearDownScreen();
    virtual void updateSeries();
    void addLatestTemperatures();

protected:
    void fillFromHistory(uint8_t room);

    touchgfx::DynamicDataGraph* graphs[Model::ROOM_COUNT];
    touchgfx::AbstractButtonContainer* toggles[Model::ROOM_COUNT];
};

#endif // TRENDSVIEW_HPP
```

`gui/src/trends_screen/TrendsView.cpp`:

```cpp
#include <gui/trends_screen/TrendsView.hpp>

TrendsView::TrendsView()
{
    graphs[0] = &kitchenGraph;
    graphs[1] = &livingGraph;
    graphs[2] = &bedroomGraph;
    toggles[0] = &kitchenToggle;
    toggles[1] = &livingToggle;
    toggles[2] = &bedroomToggle;
}

void TrendsView::setupScreen()
{
    TrendsViewBase::setupScreen();
    for (uint8_t room = 0; room < Model::ROOM_COUNT; room++)
    {
        fillFromHistory(room);
    }
    updateSeries();
}

void TrendsView::tearDownScreen()
{
    TrendsViewBase::tearDownScreen();
}

void TrendsView::addLatestTemperatures()
{
    const Model& model = presenter->getModel();
    for (uint8_t room = 0; room < Model::ROOM_COUNT; room++)
    {
        // A hidden graph is refilled when it is shown, so it does not need the point now
        if (graphs[room]->isVisible())
        {
            graphs[room]->addDataPointScaled(model.getTemperature(room, 0));
        }
    }
}

void TrendsView::updateSeries()
{
    bool anyShown = false;
    for (uint8_t room = 0; room < Model::ROOM_COUNT; room++)
    {
        const bool show = toggles[room]->getPressed();
        anyShown = anyShown || show;
        if (show == graphs[room]->isVisible())
        {
            continue;
        }
        if (show)
        {
            fillFromHistory(room);
        }
        graphs[room]->setVisible(show);
        graphs[room]->invalidate();
    }
    noSeriesText.setVisible(!anyShown);
    noSeriesText.invalidate();
}

void TrendsView::fillFromHistory(uint8_t room)
{
    const Model& model = presenter->getModel();
    graphs[room]->clear();
    for (int16_t age = model.getHistoryLength() - 1; age >= 0; age--)
    {
        graphs[room]->addDataPointScaled(model.getTemperature(room, age));
    }
}
```

- **Integer data.** `"Precision": "0.1"` gives the graphs a scale of 10, so `addDataPointScaled()` takes tenths of a degree as an `int`, the unit the Model stores. No floats are needed.
- **Invalidate after `setVisible()`.** `setVisible()` does not redraw. `invalidate()` redraws the widget's area also after the widget is hidden, so call it after showing or hiding. (`invalidateContent()` is different: it does nothing on a hidden widget.)
- **Hidden graphs.** A graph that is hidden still invalidates its area when a point is added, so the View feeds only the visible graphs and refills a graph from the Model's history when it is shown.
- **Redraw cost.** A `GraphScroll` redraws its whole plot area for every new point once it is full, because all points move. If the chart does not have to scroll, `GraphWrapAndOverwrite` (`"GraphType": "GraphWrapOverwrite"`) redraws only around the new point.
- **Pointer arrays.** `DynamicDataGraph` is the common base of the dynamic graph types, and `AbstractButtonContainer` of FlexButtons, so the View can loop over the series.


## 6. Check it

Run `tgfx check`, `tgfx generate` and `tgfx compile --simulator`, then run this session with the `simulator-cli` skill. The chart scrolls all the time, so the session uses `tick` instead of `settle`.

```
tick 1200
frame all.png
click kitchenToggle
frame no_kitchen.png
click livingToggle
click bedroomToggle
frame none.png
click livingToggle
tick 30
frame living.png
quit
```

- `all` shows three lines over the grid and the labels 15 to 30, after 40 points.
- `no_kitchen` has no orange line, and the Kitchen button has a dark border.
- `none` shows the grid and labels and the message "Select a room to show its temperature".
- `living` shows only the turquoise line, without a gap, and no message.

## Further reading

- [Dynamic Graph](../../../../docs/development/ui-development/ui-components/miscellaneous/dynamic-graph.md)
- [Custom triggers and actions](../../../../docs/development/ui-development/touchgfx-engine-features/custom-triggers-and-actions.md)
