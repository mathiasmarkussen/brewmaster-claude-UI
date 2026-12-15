# Static Graph

A Static Graph in TouchGFX is a widget that allows an application to
display data points in a coordinate system.

The Static Graph, can have its visual appearance defined via, [Graph Elements](#elements), [Grid Lines](#grid-lines) and [Labels](#labels)

*(Figure: Static Graph running in the simulator)*

If you want to show a time-serie of data as they are created, the [Dynamic Graph](dynamic-graph.md) is a better choice as it features different modes of updating.

## Widget Group
The Static Graph can be found in the Miscellaneous widget group in TouchGFX Designer.

*(Figure: Static Graph in TouchGFX Designer)*

## Properties

The properties for a Static Graph in TouchGFX Designer.

| **Property Group**     | **Property Descriptions** |
| ------------           | ---------       |
| **Name**               | *Name* of the widget. *Name is the unique identifier used in TouchGFX Designer and code*. |
| **Location**           | *X* and *Y* specify the top left corner of the widget relative to its parent.  *W* and *H* specify the width and height of the widget.  *Lock* specifies if the widget should be locked in its current X, Y, W and H. *Locking the widget also disables interacting with the widget through the screen.*  *Visible* specifies the visibility of the widget. *Making the widget invisible also disables interacting with the widget through the screen.*   |
| **Graph Area Margin**  | Margin specifies how much space for graph labels there should be.  *Top* specifies the amount of space above the graph area.  *Bottom* specifies the amount of space below the graph area.  *Left* specifies the amount of space left of the graph area.  *Right* specifies the amount of space right of the graph area. |
| **Graph Area Padding** | Padding specifies how much room around the graph elements inside the graph area there should be.  *Top* specifies the amount of room at the top of the graph area.  *Bottom* specifies the amount of room at the bottom of the graph area.  *Left* specifies the amount of room left of the graph area.  *Top* specifies the amount of room right of the graph area. |
| **Data Points** | *Number of Data Points* specifies the number of values the graph is capable of showing.  *X-axis range* specifies the range of values shown on the x-axis.  *X-axis Precision* specifies how many decimal places the graph is capable of displaying on the X-axis.  *Y-axis range* specifies the range of values shown on the y-axis.  *Y-axis Precision* specifies how many decimal places the graph is capable of displaying on the Y-axis.  *Generate Random Values* specifies whether or not random values should be initialized in code generation. *(Random values will always be shown in the Canvas of TouchGFX Designer)* |
| **Elements** | *Area*, *Boxes*, *Diamonds*, *Dots*, *Histogram* and *Line* specify which elements make up the widgets visual appearance. *More than one of each type can be added*. |
| **Vertical Grid Lines** | *Major Division* specifies whether or not to enable vertical major division grid lines.  *Minor Division* specifies whether or not to enable vertical minor division grid lines. *Can only be enabled if Major Division has been enabled*. |
| **Horizontal Grid Lines** | *Major Division* specifies whether or not to enable horizontal major division grid lines.  *Minor Division* specifies whether or not to enable horizontal minor division grid lines. *Can only be enabled if Major Division has been enabled*.  |
| **X-Axis Labels** | *Major Division* specifies whether or not to enable major division labels on the x-axis.  *Minor Division* specifies whether or not to enable minor division labels on the x-axis. *Can only be enabled if Major Division has been enabled*. |
| **Y-Axis Labels** | *Major Division* specifies whether or not to enable major division labels on the y-axis.  *Minor Division* specifies whether or not to enable minor division labels on the y-axis. *Can only be enabled if Major Division has been enabled*. |
| **Appearance** | *Alpha* specifies the transparency of the widget. *The alpha value ranges between 0 and 255 for the widget. 0 is fully transparent and 255 is solid*. |
| **Mixins**     | *Draggable* specifies if the widget is draggable at runtime.  *ClickListener* specifies if the widget emits a callback when clicked.  *FadeAnimator* specifies if the widget can animate changes to its *Alpha* value.  *MoveAnimator* specifies if the widget can animate changes to *X* and *Y* values. |

### Precision

Internally the Static Graph stores all data points in a 32 bit integer, therefore to add and display data points with a certain number of digits denoting the degree of accuracy, a level of precision can be defined.

If for example the level of precision is set to 0.1, each data point added to the Static Graph, will be multiplied by 10 internally, thereby simulating one digit of precision. However it must be noted that as the level of precision increases, the highest/lowest possible value lowers/increases by the factor of the precision specified.
The precision can be selected individually for the X-axis and Y-axis.

| **Level of Precision** | **Lowest Possible Value** | **Highest Possible Value** |
| ---------------------- | ------------------------- | -------------------------- |
| 1                      | -1 Billion                | 1 Billion                  |
| 0.1                    | -100 Million              | 100 Million                |
| 0.01                   | -10 Million               | 10 Million                 |
| 0.001                  | -1 Million                | 1 Million                  |
| 0.0001                 | -100 Thousand             | 100 Thousand               |

*The lowest/highest numbers given above are rough estimations*

### Adding data to a Static Graph

Data points can easily be added to the Graph using the *addDataPoint*
methods in code. When a data point is added to the graph it is
internally scaled according to the precision set on the axis. For
example assume that you have selected precision "0.1" on both X and Y
axis, and add the datapoint (10, 20). The values will then be
converted to x=100 and y=200 internally in the graph to represent
x=10.0 and y=20.0.

You can also add floating point values. The value is then scaled and
rounded to match the precision. E.g. the values x=10.12f and y=10.18f
is internally represented as x=101, y=102.

The third possibility is to add already scaled values. In this case
the values are not converted. The values x=101 and y=202 will be
stored internal without conversion to represent x=10.1 and y=20.2.

| **Method** | **Description** |
|------------|-----------------|
| int16_t addDataPoint(int x, int y) | Adds the datapoint (x,y) to the graph. The values are scaled according to the precision set on the Graph.|
| int16_t addDataPoint(float x, float y) | Adds the datapoint (x,y) to the graph. The values are scaled according to the precision set on the Graph.|
| int16_t addDataPointScaled(int x, int y) | Add the datapoint (x,y) to the graph. The values are not scaled.|

The following code adds 4 points to a graph (axis from 0 to 100 with precision 0.1):

```cpp
    graph1.addDataPointScaled(100, 300); // x=10.0, y=30.0
    graph1.addDataPoint(40,40);          // x=40.0, y=40.0
    graph1.addDataPointScaled(720,802);  // x=72.0, y=80.2
    graph1.addDataPoint(90.0f,30.0f);    // x=90.0, y=30.0
```

*(Figure: Static Graph after adding data)*

When you use the addDataPoint methods to add data, the graph
automatically redraws the relevant parts of the graph.

### Graph Area, Margin and Padding

The Static Graph renders all graph elements and grid lines in a Graph Area, incapsulated by padding and margin. If both padding or margin are defined as zero, the Graph Area will follow the the size given to the Static Graph.

To make space for labels along the x- and y-axis, a margin can be defined.
The Margin settings move the graph area that contains the graph elements *(Area, Boxes, Diamonds, etc.)* inside the widget, reserving space for labels along the x- and y-axis.

In the figure below the red area represents a 20 px margin added to right, top, left and bottom.

Depending on their sizes, some elements will not be shown fully if they are positioned close to the edges of the Graph Area, therefore a padding can be defined.
The Padding settings add some padding inside the graph area that contains the graph elements *(Area, Boxes, Diamonds, etc.)*, this will allow Grid lines, Boxes, Dots, Diamonds, Histogram and Line elements drawn at the edges of the Graph Area to be drawn fully.

Padding can also be used to create extra space between the labels along the axes and the Graph Area.

In the figure below the orange area represents a 20 px padding added to right, top, left and bottom. It also shows how the Boxes element is allowed to draw into the padded area.

*(Figure: Static Graph margin and padding example)*

### Elements

The Static Graph has six available element types to display data: Area, Boxes, Diamonds, Dots, Histogram and Line

#### Area

The Area element will fill the area below the line connecting the data points in the graph.

*(Figure: Static Graph Area example)*

| **Property**   | **Property Description** |
| ------------   | ---------       |
| **Image** | Specifies which image to use as fill for the area. |
| **Color** | Specifies which color to use as fill for the area. |
| **Baseline** | Specifies the base of the area drawn. Normally, the base is 0 which means that the area is drawn below positive y values and above negative y values. |
| **Alpha** | Specifies the transparency of the area. *The alpha value ranges between 0 and 255 for the widget. 0 is fully transparent and 255 is solid*. |

##### API Reference
**Further reading:**
- API reference for the GraphElementArea class (`touchgfx/widgets/graph/GraphElements.hpp`)

#### Boxes

The Boxes element will draw a square box for every data point in graph.

*(Figure: Static Graph Boxes example)*

| **Property**   | **Property Description** |
| ------------   | ---------       |
| **Color** | Specifies which color to use as fill for the boxes. |
| **Box Size** | Specifies the size of the boxes. |
| **Alpha** | Specifies the transparency of the boxes. *The alpha value ranges between 0 and 255 for the widget. 0 is fully transparent and 255 is solid*. |

##### API Reference
**Further reading:**
- API reference for the GraphElementBoxes class (`touchgfx/widgets/graph/GraphElements.hpp`)

#### Diamonds

The Diamonds element will draw a diamond (a square with the corners up/down/left/right) for every data point in graph.

*(Figure: Static Graph Diamonds example)*

| **Property**   | **Property Description** |
| ------------   | ---------       |
| **Image** | Specifies which image to use as fill for the diamonds. |
| **Color** | Specifies which color to use as fill for the diamonds. |
| **Diamond Size** | Specifies the size of the diamonds |
| **Alpha** | Specifies the transparency of the diamonds. *The alpha value ranges between 0 and 255 for the widget. 0 is fully transparent and 255 is solid*. |

##### API Reference
**Further reading:**
- API reference for the Graph Element Diamonds class (`touchgfx/widgets/graph/GraphElements.hpp`)

#### Dots

The Dots element will draw a circular dot for every data point in graph.

*(Figure: Static Graph Dots example)*

| **Property**   | **Property Description** |
| ------------   | ---------       |
| **Image** | Specifies which image to use as fill for the dots. |
| **Color** | Specifies which color to use as fill for the dots. |
| **Dot Size** | Specifies the size of the dots |
| **Alpha** | Specifies the transparency of the dots. *The alpha value ranges between 0 and 255 for the widget. 0 is fully transparent and 255 is solid*. |

##### API Reference
**Further reading:**
- API reference for the GraphElementDots class (`touchgfx/widgets/graph/GraphElements.hpp`)

#### Histogram

The Histogram element is used to draw blocks from the x-axis to the data point in the graph. If more graphs are placed on top of each other, the histogram can be moved slightly to the left/right.

*(Figure: Static Graph Histogram example)*

| **Property**   | **Property Description** |
| ------------   | ---------       |
| **Image** | Specifies which image to use as fill for the histogram. |
| **Color** | Specifies which color to use as fill for the histogram. |
| **Bar Width** | Specifies width of the histogram bars. |
| **Bar Offset** | Specifies bar offset along the horizontal axis. |
| **Baseline** | Specifies the base of the histogram drawn. Normally, the base is 0 which means that the histogram is drawn below positive y values and above negative y values. |
| **Alpha** | Specifies the transparency of the histogram. *The alpha value ranges between 0 and 255 for the widget. 0 is fully transparent and 255 is solid*. |

##### API Reference
**Further reading:**
- API reference for the GraphElementHistogram class (`touchgfx/widgets/graph/GraphElements.hpp`)

#### Line

The Line element will draw a line with a given thickness through the data points in the graph.

*(Figure: Static Graph Line example)*

| **Property**   | **Property Description** |
| ------------   | ---------       |
| **Image** | Specifies which image to use as fill for the line. |
| **Color** | Specifies which color to use as fill for the line. |
| **Line Width** | Specifies the width of the line |
| **Alpha** | Specifies the transparency of the line. *The alpha value ranges between 0 and 255 for the widget. 0 is fully transparent and 255 is solid*. |

##### API Reference
**Further reading:**
- API reference for the GraphElementLine class (`touchgfx/widgets/graph/GraphElements.hpp`)

### Grid Lines

The Static Graph can have horizontal and vertical grid lines in both major and minor divisions.

Minor divisions are overruled by major divisions, such that minor divisions will not be drawn on locations where major divisions are present.

*(Figure: Static Graph Grid Lines example)*

| **Property**   | **Property Description** |
| ------------   | ---------       |
| **Color** | Specifies which color to use as fill for the grid line. |
| **Interval** | Specifies the interval at which grid lines should be drawn |
| **Line Width** | Specifies the width of the grid line |
| **Alpha** | Specifies the transparency of the line. *The alpha value ranges between 0 and 255 for the widget. 0 is fully transparent and 255 is solid*. |

#### API Reference
**Further reading:**
- API reference for the GraphElementGridBase class (`touchgfx/widgets/graph/GraphElements.hpp`)
- API reference for the GraphElementGridX class (`touchgfx/widgets/graph/GraphElements.hpp`)
- API reference for the GraphElementGridY class (`touchgfx/widgets/graph/GraphElements.hpp`)

### Labels
.
The Static Graph can have x-axis and y-axis labels displaying the value in both major and minor divisions.

Minor divisions are overruled by major divisions, such that minor divisions will not be drawn on locations where major divisions are present.

*(Figure: Static Graph Labels example)*

| **Property**   | **Property Description** |
| ------------   | ---------       |
| **Position** | Specifies the location of the labels. Possible locations for x-axis labels are "Top" and "Bottom" Possible locations for y-axis labels are "Left" and "Right" |
| **Text** | *ID* specifies the text that is used. *If the widget uses an auto-generated text, the ID will display 'Auto-generated'*.  *Translation* specifies the content of the text to be displayed.  *Typography* specifies the format of the text.  *Alignment* specifies the horizontal alignment of the text.  For more details on text configuration, refer to the [Using texts and fonts](../../touchgfx-engine-features/texts-and-fonts.md) section. |
| **Text Rotation** | Specifies the rotation of the labels, possible values are "0", "90", "180" and "270". |
| **Text Color** | Specifies which color to use as fill for the labes. |
| **Interval** | Specifies the interval at which labels should be drawn |
| **Number of Decimals** | Specifies the number of decimals the labels along the axis should show. |
| **Decimal Separator** | Specifies whether to use ',' or '.' as the decimal separator. |
| **Alpha** | Specifies the transparency of the line. *The alpha value ranges between 0 and 255 for the widget. 0 is fully transparent and 255 is solid*. |

#### API Reference
**Further reading:**
- API reference for the GraphLabelsBase class (`touchgfx/widgets/graph/GraphLabels.hpp`)
- API reference for the GraphLabelX class (`touchgfx/widgets/graph/GraphLabels.hpp`)
- API reference for the GraphLabelsY class (`touchgfx/widgets/graph/GraphLabels.hpp`)

## Interactions

The actions and triggers supported by a Static Graph in TouchGFX Designer.

### Actions

| **Standard widget actions** | **Description** |
| ----------                  | --------------- |
| **Move widget**             | Move a widget to a new position over time. |
| **Fade widget**             | Modify alpha value of widget over time. |
| **Hide widget**             | Hides a widget (sets visibility to false). |
| **Show widget**             | Make a hidden widget visible (sets visibility to true). |

### Triggers

| **Trigger**             | **Description** |
| ----------              | --------------- |
| **Graph Clicked**       | A Static Graph has been clicked. |
| **Graph Dragged**       | A Static Graph has been dragged across. |

## Performance

The Static Graph performance will vary, depending upon the setup of the widget. Certain graph elements will be faster to draw than others.

[Boxes](#boxes) and [Histogram](#histogram) are the fastest performing graph elements, because they do not have to read any pixel data or do any complicated calculations.

[Area](#area), [Diamonds](#diamonds), [Dots](#dots) and [Line](#line), are CanvasWidgets and are heavily dependent on the MCU for rendering.

For more details on drawing performance, read the [General UI Component Performance](../general-ui-component-performance.md) section.

## Examples

### Generated Code

In the generated code for the View base class we can see how TouchGFX Designer sets up a Static Graph.

**Screen1ViewBase.cpp**

```cpp
graph1.setScaleX(10);
graph1.setScaleY(10);
graph1.setPosition(80, 16, 320, 240);
graph1.setGraphAreaMargin(0, 20, 0, 22);
graph1.setGraphAreaPadding(15, 0, 20, 0);
graph1.setGraphRangeX(0, 100);
graph1.setGraphRangeY(0, 100);

graph1Line1Painter.setColor(touchgfx::Color::getColorFromRGB(20, 151, 197));
graph1Line1.setPainter(graph1Line1Painter);
graph1Line1.setLineWidth(2);
graph1.addGraphElement(graph1Line1);
```

> **Tip:** You can use these functions and the others available in the DynamicGraph class in user code. Remember to force a redraw by calling `dynamicGraph.invalidate()` if you change the appearance of the widget.

### TouchGFX Designer Examples

To further explore the Static Graph, try creating a new application within TouchGFX Designer with the following UI templates:

*(Figure: Static Graph Example UI template in TouchGFX Designer)*

## API Reference

**Further reading:**
- API reference for the Graph class (`touchgfx/widgets/graph/Graph.hpp`)
- API reference for the GraphData class (`touchgfx/widgets/graph/Graph.hpp`)
- API reference for the StaticDataGraph class (`touchgfx/widgets/graph/AbstractDataGraph.hpp`)
- API reference for the AbstractDataGraph class (`touchgfx/widgets/graph/AbstractDataGraph.hpp`)
