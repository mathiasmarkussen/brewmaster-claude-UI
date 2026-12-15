# Performance

In this section we will discuss performance aspects of an embedded
graphical user interface.

A high performance is here defined as getting a high frame rate while
still obtaining the desired graphical effects and animations.

Let's recall from the previous section how the frame rate of the user
interface is affected by the main loop. Assume again that there is a
parallel RGB display attached to the LTDC and two framebuffers.
The basic situation is illustrated below:

*(Figure: Double framebuffers)*

As the display is assumed refreshed 60 times each second there is approximately
16 ms between each refresh. The calculation is this:

1 s / 60 = 0.01667 s = 16.67 ms.

TouchGFX starts drawing frame 1 into framebuffer 2 at the time where the
transfer of framebuffer 1 has started. If the rendering of
frame 1 is finished before the next transfer starts we can transfer framebuffer 2.
If not finished within 16.67 ms framebuffer 1 is transferred
again and the display will appear unchanged:

*(Figure: Main loop time above 16.67 ms)*

This situation is denoted a lost frame.

The time for the collect and update phases are typically minuscule, e.g. less than 1 ms, and therefore more or less negligible when considering the overall time taken of the main loop. Therefore, in the following and in general, when considering render time, this includes the collect and update phases.

If the rendering time in many frames exceeds the 16.67 ms time limit the
frame rate on the display will be 30 frames per second (fps).

If the rendering generally is shorter than 16.67 ms, but in some
frames longer than 16.67 ms, the frame rate may be close to 60 fps in
average, but the animation may not appear fluent to the
user. Depending on the application it can look like some steps in the
animation are fast and some are slow. This is not desirable.

The rendering time can also be even longer. If it is just above 33 ms,
the frame rate will drop to 20 fps as we only have a new frame ready on
every third transfer.

|FPS|Max rendering time|
|---|------------------|
|60 | 16.67 ms         |
|30 | 33.34 ms         |
|20 | 50.00 ms         |
|15 | 66.67 ms         |

The table shows the maximum rendering time (including the collect and
update phases) that is available for a given frame rate.

To achieve a good performance of a user interface it can be very
beneficial to check and monitor the frame rate regularly. Two
approaches can be used:

* Measure the rendering time
* Count the lost frames

## Measuring the Rendering Time

The first approach of measuring the rendering time gives the most
detailed information. The idea is basically to measure the time from
the frame transfer to the end of the rendering phase.
The graphics engine calls a function on the GPIO class when the
collect phase starts and makes another call when the rendering phase
ends. The application defines these functions and can hook into them to
perform measurements.

The measurements can be done in two ways:
* Use an external timing device like an oscilloscope:
  To measure using an oscilloscope, the application should implement
  the `set(GPIO_ID)` and `clear(GPIO_ID)` methods from the `GPIO` interface.
  The oscilloscope can then measure the rendering time as the time elapsed
  while the output is high.
* Use an internal timer:
  Another approach is to use an internal timer, like the sysTick
  timer. When the GPIO::set(RENDER_TIME) is called the application can
  save the value of the timer in a variable. When the clear call is
  made the application can read the timer again and subtract the
  previous value to get the render time. The speed of the timer will
  define the resolution of the measurement. The application must
  somehow make the render time visible. One way is to save the value
  in a global variable and maybe show the value on the screen in a
  TextArea. The value can also be checked with a debugger.

## Counting the Lost Frames

The graphics engine counts the number of transfers that has
occurred during the last collect-update-rendering phase. The
application can easily check this value to see if a frame
was lost and the frame rate therefore lowered.

The count is available in the *HAL* class:

```cpp
void handleTickEvent() {
  tickCounter += 1;
  if (HAL::getInstance()->getLCDRefreshCount() > 1) {
    //Alert programmer somehow
    ...
  }
}
```

### Compensating for Lost Frames

When frames are lost and the frame rate of one of our animations therefore lowered we can compensate to a certain degree. We can either:
* wait it out - let the animation go on, resulting in a longer animation duration, and possibly unsmooth animation.
* skip some frames - make sure that the overall animation does not take more time than intended by skipping frames.

TouchGFX can be instructed to automatically skip some frames, when frames are lost. This can be accomplished by ticking animations more than once per actual frame. This can help in making animations more fluent when the render time is uneven.

**HAL.hpp**

```cpp
void setFrameRateCompensation(bool enabled)
```

## What Affects the Rendering Time?

A number of different things affect the rendering time: The size of
the updated parts, the use of layering, the complexity of the widgets,
and the available hardware support for the rendering.

### How Much of the Screen Is Updated?

The rendering time is generally proportional to the number of pixels
that must be updated. So if an animation takes too long time to render,
a possible fix is to reduce the area of the animation. For example, if
you have a rotating image and the performance is not good enough, the
performance can be improved by reducing the size of the image.

*(Figure: Reducing image size reduces the rendering time)*

Remember that the graphics engine redraws the
areas that the application invalidated. This means that it is
important to only invalidate the areas that actually require a
refresh.

*The larger the invalidated areas, the longer the render time.*

### The Number of Layers in the Graphics

In a typical application the graphics will consist of different
elements that are stacked upon each other. If one of the elements is
updated all the elements must typically be redrawn.

A typical example of this is a background image, a frame, and some
text:

*(Figure: Layering graphical elements)*

This user interface is created by putting a TextArea widget on
top of an Image widget showing a transparent frame. Both on top of
the background Image:

*(Figure: Layering graphical elements in TouchGFX Designer)*

This solution is used very often in applications. It is a very easy
solution with a high flexibility, as it is, for example, possible to
change the frame at runtime or move the frame and the text on the
background.

The problem regarding rendering time is that if the text is updated at
runtime and needs to be redrawn, the graphics engine also needs to
redraw the background and the frame; and then the new text. This increases
the time to render the text considerably.

*The more layers in an invalidated area, the longer the render time.*

### The Complexity of Rendering the Pixels

Not all pixels are equally difficult to render to the framebuffer. In
all types of rendering the graphical engine must write the resulting
pixel to the framebuffer. But the cost of calculating the pixel to
write differs.

The fixed color, e.g. used in the Box Widget, has the lowest cost, as
the calculation of a pixel is done once and reused for all the
pixels. This means that we can get a very high performance by using a
lot of Boxes. This is not recommended as the user interface will not
be of high quality.

An image has the next lowest cost of pixel calculation since the
pixels are stored in a ready to use format in the bitmaps. Calculating
the pixel to write to the framebuffer is a matter of loading the color
value from the correct place in the bitmap.

Text bears a cost comparable to images as the individual letters are
actually represented as small images. In practice the cost is higher
as the high number of small images gives rise to a considerable
"start-stop" cost. For example the calculation of the position of the
individual letters. In order for text to look as nice as possible, it
is represented as small images with transparency, see the notes on
transparency below.

Rotated or scaled images are more expensive. The task is again to load
the pixel value from the bitmap, but this time it is a more time
consuming calculation because the graphics engine has to incorporate
the scaling and rotation.

Geometric elements like a circle are even more expensive. This time we
cannot load the pixel color from a bitmap, but we have to calculate
both the shape of the circle and the color of individual pixels in the
circle.

Transparency adds to the cost of drawing an element. An element is
transparent if some of the pixels are not solid. This increases the
cost of drawing as the graphical engine first has to draw the element
behind the transparent element (as we saw in the "text in a frame"
section). Secondly the graphical engine then has to combine the
background pixel with the pixel of the transparent element and write
the result to the framebuffer. This calculation takes considerably
more time than just writing the calculated pixel.

*(Figure: Box, Image, rotated Image, and circle. Solid elements in the first row. Transparent elements below.)*

Transparency always gives you an extra layer. But putting solid pixels
on top of other solid pixels does not always increase the number of
layers. The graphical engine tries not to draw pixels that are covered
by other solid pixels, as this would be a waste of precious time.

*The more expensive elements in the invalidated area, the longer the render time.*

Remember that it is only the elements that are part of the invalidated
area that add to the rendering time. Elements outside of the
invalidated areas do not impact the rendering time.

Read more about ui components and performance [here](../development/ui-development/ui-components/general-ui-component-performance.md).

### Hardware Support for Rendering

Some STM32 microcontrollers contain graphical accelerators.
These accelerators can reduce rendering time, as the accelerators
can run in parallel with the microcontroller core. The core will
then be able to run other tasks, while the accelerators render graphics.

The accelerators are automatically used by TouchGFX when available.

## When Should You Consider Rendering Time

Rendering time is not equally important all the time. You should pay
attention to the rendering time when a slow frame rate is visible to
the user. This is typically the case when you have an animation
running on part of the screen (like a rotating icon) or when you move
or slide something across the screen. If the update frequency is low
it will appear step-wise instead of fluent to the user. If this is the
case you should check the rendering time.

On the other hand, if you replace the whole screen with a new screen,
it is normally not visible to the user if the frame rate dropped
significantly during the change. This is because the user cannot see
when the rendering started, but only when it finished.

These two rules mean that for animated elements (e.g. moving) you
should use few layers and refrain from using complex elements and many
layers. For other parts of the screen, this could be unproblematic.

*(Figure: Analog clock and a scroll list)*

In this example we have an analog clock on the left. The three clock
hands are rendered by rotating small elongated images. This is
normally fine as the hands do not move all the time. But if we wanted
to move the clock around on the screen, they would be redrawn in every
frame and that could be problematic, as drawing rotated images is
typically time consuming.

On the right we have a scroll list. The user can move this list of
numbers up and down, so we need a high frame rate for the user
interface to appear responsive. Therefore it is important that we
consider the rendering time of the elements in the scroll list or
reduce the size of the scroll list.

## Optimize Performance by Invalidating Content
Normally the entire widget is invalidated, but the graphics engine has
the ability to only invalidate the content of a widget, instead of the
entire widget. By reducing the area to invalidate, the render time will
often be noticeably shorter. The improvement in render time depends on:
 - The size of the area covered by the widget content relative to the
   size of the entire widget.
 - The background widget(s) partly or fully covered by the widget.

The following figures illustrate the concept of invalidating content, by
using the TextArea widget as an example. Figure 1 shows the entire
area of the widget. Figure 2 shows the invalidated area when using
`TextArea::invalidate()`. Figure 3 shows the invalidated area when using
`TextArea::invalidateContent()`.

*(Figure: Figure 1. TextArea spanning across the entire screen width)*
*(Figure: Figure 2. Invalidated area (red) when using TextArea::invalidate())*
*(Figure: Figure 3. Invalidated area (green) when using TextArea::invalidateContent())*

### Example using TextArea::invalidateContent()
In cases where the widget is overlapping other widgets, these other widgets
will need to be redrawn when the entire TextArea is invalidated using
`TextArea::invalidate()`. By using `TextArea::invalidateContent()` instead,
we minimize the risk of unnecessary invalidating and redrawing widgets.
This is especially true for expensive widgets, e.g. Circle, Gauge, etc.

The figure below illustrates how we avoid invalidating a background widget
(Image - ST logo) using `TextArea::invalidateContent()`. The background
widget would have been invalidated and redrawn if we used `TextArea::invalidate()`.

*(Figure: Example using TextArea::invalidateContent())*

## Tips To Get Good Performance

We end this section with a summary of the tips to obtain a good performance:

* **Do not redraw unchanged things**
  Make sure that you do not accidentally invalidate unnecessary parts
  of the display. This reduces the performance without any benefit.
* **Find balance between quality and speed**
  Reducing the complexity of the elements can improve the
  performance. A good balance between this and the performance is
  often the key.
* **Utilize hardware capabilities**
  The capability of a microcontroller with hardware acceleration is
  often higher than a microcontroller without. Consider
  using a microcontroller with hardware acceleration.
* **Replace calculated graphics with images**
  The calculated circle is slower than an image of a circle. In
  general images can replace many static elements.
* **Adjust display refresh rate**
  As we discussed in the beginning of this section is the refresh rate
  a hard limit for the rendering time. If the rendering time exceeds
  the refresh rate, the frame rate drops. If your rendering time
  is just a little above the refresh rate, it may be possible to lower
  the refresh rate of the display to e.g. 55 Hz (corresponding to 18.2
  ms), and keep the high frame rate.

### Framebuffer strategies

The Partial Framebuffer, Emulated Framebuffer, and Hybrid Double Buffer strategies render
updated graphics in small slices. To keep rendering time low, reduce the use of widgets that
are expensive to draw in multiple small areas, such as TextArea with automatic line wrapping, Circle, Video,
and SVGs.
Widgets such as Box, image based Widgets, and TextureMapper have very little overhead in this
rendering pattern.

For the Emulated framebuffer strategy it is important to have an even load. It is adviced to separate expensive elements.

## Graphics Accelerators

A common way to achieve high performance is to use an STM32 MCU with a
graphics accelerator. The STM32 MCU family mainly uses two graphics
accelerators: Chrom-ART and NeoChrom GPU. Chrom-ART is also called DMA2D,
and NeoChrom GPU is also called GPU2D.

The Chrom-ART accelerator is capable of copying and blending images
between the image storage and the frame buffer. NeoChrom GPU can do the
same, but is also capable of texture mapping and vector graphics.

Chrom-ART comes in three versions. The first version of Chrom-ART is
capable of copying and blending. The second version is also capable of
converting YCbCr data to RGB. This improves the JPEG decoding performance.
The third version is called Chrom-ART2 (DMA2D3) and is command-list based,
supports more image formats, and is capable of down-scaling with nearest-neighbor.

Compared to Chrom-ART, NeoChrom GPU is capable of accelerating
more graphical operations and has a richer feature set.

NeoChrom GPU comes in two versions: NeoChrom GPU and NeoChromVG GPU.
NeoChromVG GPU has the same feature set as NeoChrom GPU, but also has
full hardware acceleration of vector rendering.

|**Graphic feature**|**Chrom-ART**|**Chrom-ART2**|**NeoChrom GPU**|**NeoChromVG GPU**|
|-------------------|-------------|--------------|----------------|------------------|
|Supported formats (with TouchGFX)|ARGB8888, RGB888, RGB565, A8, A4, L8-888, L8-8888|ARGB8888, RGB888, RGB565, A8, A4, A2, A1, L8-565, L8-888, L8-8888| ARGB8888, RGB888, RGB565, A8, A4, A2, A1 | ARGB8888, RGB888, RGB565, A8, A4, A2, A1 |
| Command list based| No          | Yes          | Yes            | Yes              |
| Drawing           | Rectangles  | Rectangles   | Rectangles, Pixels, Line, Triangle, Quadrilaterals with  multi-sample anti-aliasing (MSAA)| Rectangles, Pixels, Line, Triangle, Quadrilaterals with  multi-sample anti-aliasing (MSAA)|
| Blitting          | Copy, alpha blending, pixel format conversion |Copy, alpha blending, pixel format conversion | Copy, alpha blending, pixel format conversion, color keying| Copy, alpha blending, pixel format conversion, color keying|
| Scaling           | No          | Yes (down-scaling with nearest neighbor) | Yes | Yes |
| Texture Mapping   | No          | No           | Yes            | Yes              |
| Vector Graphics   | No          | No           | No*            | Yes              |

\* Vector Graphics are partially hardware-accelerated with NeoChrom GPU when using TouchGFX. Full hardware acceleration for Vector Graphics is available with NeoChromVG GPU.

With these capabilities available many TouchGFX Widgets are
accelerated:

|**Widget**|**Chrom-ART**|**Chrom-ART2**|**NeoChrom GPU**|**NeoChromVG GPU**|
|------------------------------------------------------|---------|---------|-------|-------|
|Box, BoxWithBorder                                    | Yes     | Yes     |  Yes  |  Yes  |
|Image, AnimatedImage, TiledImage, SnapshotWidget      | Yes     | Yes     |  Yes  |  Yes  |
|Button, ButtonWithIcon, ButtonWithLabel, ToggleButton | Yes     | Yes     |  Yes  |  Yes  |
|RadioButton, RepeatButton                             | Yes     | Yes     |  Yes  |  Yes  |
|PixelDataWidget                                       | Yes     | Yes     |  Yes  |  Yes  |
|TextArea, TextAreaWithWildcard, Keyboard              | Partly  | Yes     |  Yes  |  Yes  |
|ScalableImage                                         | No      | Partly  |  Yes  |  Yes  |
|TextureMapper, AnimatedTextureMapper                  | No      | No      |  Yes  |  Yes  |
|Circle, Line, Graph                                   | No*     | No*     |  No*  |  No*  |
|SVG                                                   | No*     | No*     |  No** |  Yes  |

\* The drawing/blending of pixels to the framebuffer is done by Chrom-ART or NeoChrom GPU, but the shape calculations are done in software.

\** SVG rendering is partially hardware accelerated with NeoChrom GPU and fully accelerated with NeoChromVG GPU.

The operations that are not hardware-accelerated are software-rendered
(implying a higher CPU load, and lower performance). As the table above
shows, NeoChrom GPU can accelerate widgets like ScalableImage and
TextureMapper. This means that we can use those widgets to a greater
extent while keeping a high performance.

Read more about TouchGFX with NeoChrom [here](../development/scenarios/touchgfx-on-gpu2d.md).
