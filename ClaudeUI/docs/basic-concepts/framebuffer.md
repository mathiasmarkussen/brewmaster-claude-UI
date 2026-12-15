# Framebuffer

A framebuffer is a piece of memory that is updated by the graphics engine to
contain the next image to be shown on the display.

The framebuffer is a contiguous part of RAM of a given size.

*(Figure: Framebuffer memory)*

A framebuffer has an associated width and height.
Therefore we typically think of a framebuffer as being a two dimensional part of memory, indexable
by x, y coordinates.

*(Figure: 2D framebuffer memory)*

A framebuffer has an associated color format.
Each entry in the framebuffer will be a color in this color format.
We will refer to each such entry in the framebuffer as a pixel.

We can update the color of a pixel at position x,y in the framebuffer by calculating the memory address
of the pixel within the framebuffer and updating the stored color.

```cpp
uint32_t pixelAddress = x + y * WIDTH;
framebuffer[ pixelAddress ] = newColor;
```

Similarly we can obtain the color of a pixel in the framebuffer and use this in calculations. For instance darkening the color
of a pixel in the framebuffer (assuming we have a `darken` function available).

```cpp
uint32_t pixelAddress = x + y * WIDTH;
framebuffer[ pixelAddress ] = darken( framebuffer[ pixelAddress ] );
```

Often the framebuffer memory is not written and read pixel by pixel as above, but by utilizing the underlying hardware capabilities of the system, e.g. the Chrom-ART DMA.

## Colors

In TouchGFX the pixel color format of a framebuffer can be either:

- **Grayscale** 1, 2 or 4 bits per pixel (bpp) grayscale, or
- **High or true color** 16, 24 or 32 bpp color

The more bits per pixels used the more distinct colors can be represented by the framebuffer, moreover the more bits per pixels used the more memory will be consumed by the framebuffer.

## Display

The contents of the framebuffer is what is ultimately transferred to and seen on the physical display.
Therefore it is very common to have the same pixel width and height of the framebuffer and the display.

*(Figure: 24 bpp framebuffer contents and resulting display)*

**Further reading:**
See the section on [display technologies](../development/hardware-selection/hardware-components/hardware-selection-display.md) to learn more on different display types.

## Location of framebuffer

One oversimplified view of a microcontroller based graphics system is here.

*(Figure: Oversimplified view of graphics system)*

A framebuffer can be placed either internally in the MCU or in external RAM.

*(Figure: Possible locations of framebuffer)*

Each possible location has potential benefits and drawbacks.

### Internal RAM

Placing the framebuffer in RAM internal to the MCU makes the read and write access to the framebuffer
as fast as possible. This means that your TouchGFX application will run as smooth as possible.
Conversely, internal RAM is a very scarce resource and one that is used by many
parts of a system, therefore occupying a large part of this with a framebuffer might be infeasible.

If feasible, having a framebuffer in internal RAM, could reduce the overall cost of the system as
no additional RAM is needed.

### External RAM

If the system has external RAM, placing the framebuffer here is an alternative to placing it in internal RAM.
The read and write access to external RAM will typically be slower than to the internal RAM,
but the amount of external RAM will typically be much larger. Therefore this is sometimes the only viable solution.

The MCU might have capabilities, like caching, that makes access to external RAM faster.
See the section on [MCU](../development/hardware-selection/hardware-components/hardware-selection-mcu.md) for details.

### Display with GRAM

Depending on the type of display in the system there might be memory embedded on the display (often called GRAM).
This memory holds the contents of the "physical" pixels of the display.
Having this pixel memory in the display implies that the MCU can be idle while the display is still alive.

Placing a TouchGFX framebuffer in the RAM of the display is not possible, as the memory of the display is not memory mapped and is not intended nor suitable for random pixel reads or writes.
Instead TouchGFX places the framebuffer in internal or external RAM and transfers this to the display RAM when appropriate.

## Memory consumption

The amount of colors and the number of pixels in the framebuffer determines the memory consumed by the framebuffer.

In general the amount of memory used by a framebuffer is
** width \* height \* color depth in bits / 8 ** bytes.

| Resolution (pixels) | Colors (bpp) |          Calculation  | Memory consumed (byte) |
| ------------------: | -----------: | --------------------: | ---------------------: |
|             800x480 |       16 bpp | 800 \* 480 \* 16 / 8  |               768,000 B |
|             480x272 |       24 bpp | 480 \* 272 \* 24 / 8  |               391,680 B |
|             100x100 |        8 bpp | 100 \* 100 \*  8 / 8  |                10,000 B |

When having more than one framebuffer the amount of memory consumed will be correspondingly larger. For example when having a double buffering scheme, using two framebuffers, will consume twice the amount of memory.

When having less than one framebuffer the amount of memory is explicitly allocated and controlled by the application. The memory consumption is therefore completely customizable, but be warned that using too little will harm the overall graphics performance.

## Framebuffer Strategies
Framebuffer strategy is a core feature, that enables you to make the
most optimal match between TouchGFX rendering and your existing
hardware (MCU, RAM and Display). In case you are selecting new
hardware, it is recommended to get familiar with the available
framebuffer strategies in relation to your use case. The right
choice can help optimize your hardware cost, i.e. assist you in
selecting the minimum required hardware in terms of the amount of RAM
for framebuffer(s) and the suitable display interface.

A framebuffer strategy defines how much RAM is used for framebuffers
and controls how TouchGFX renders to the RAM. The strategy must match
the available RAM and the type of display in the system. TouchGFX
offers four different strategies, applicable on display systems with
and without GRAM. Below is an overview of the strategies, highlighting
their advantages and drawbacks in relation to display systems.

The first two tables below shows which strategies are relevant for displays with and without GRAM.
The third table has more details.

#### Displays without GRAM

| Strategy     | Advantages | Drawbacks | Use Cases |
|--------------|-------------|-----------|-----------|
| Double       | No risk of tearing. Optimal time for rendering | RAM for 2 framebuffers | High performance UIs |
| Hybrid Double| Optimal access to external RAM| Uses more RAM than double buffering | High performance UIs on large resolutions |
| Single       | Only RAM for 1 framebuffer | Risk of tearing, suboptimal time for rendering | High - Moderate performance UIs |
| Partial      | Only RAM for less than a framebuffer | Higher risk of tearing, higher CPU load | Moderate - Low performance UIs |

#### Displays with GRAM

| Strategy | Advantages | Drawbacks | Use Cases |
|----------|-------------|-----------|-----------|
| Double   | No risk of tearing. Optimal time for rendering| RAM for 2 framebuffers | High performance UIs |
| Hybrid Double| Optimal access to external RAM| Uses more RAM than double buffering | High performance UIs on large resolutions |
| Single   | Only RAM for 1 framebuffer. No risk of tearing | Suboptimal time for rendering | High - Moderate performance UIs |
| Partial  | Only RAM for less than a framebuffer | Risk of tearing | Moderate - Low performance UIs |

#### Detailed comparison.

| Comparison | Partial FB | Emulated FB | Single framebuffer | Hybrid Double framebuffer | Double framebuffer |
|-----------|------------|-------------|--------------------|---------------------------|--------------------|
| HW Requirements | GRAM in the display; SPI or parallel 8080/6800 interface | LTDC + Chrom-GRC (GFXMMU) | N/A | MCU with 2D DMA for block copies | N/A |
| SPI (with GRAM) | Yes | No | Yes | Yes | Yes |
| QSPI (with GRAM) | Yes | No | Yes | Yes | Yes |
| Parallel 8080/6800 (with GRAM) | Yes | No | Yes | Yes | Yes |
| MIPI-DSI command mode (with GRAM) | Yes | No | Yes | Yes | Yes |
| QSPI (without GRAM) | No | Yes | Yes | Yes | Yes |
| RGB-TFT | No | Yes | Yes | Yes | Yes |
| MIPI-DSI video mode | No | Yes | Yes | Yes | Yes |
| Relative memory need (SRAM) | Smallest (~10% of a single framebuffer) | 25% of a single framebuffer | 1 full framebuffer (H x W x Bpp) | 2 full framebuffers plus internal rendering blocks | Largest: 2x full framebuffers |
| Framebuffer size (320x240, 16bpp) | 15KB | ~25KB | 150KB | 300KB + rendering blocks | 300KB |
| Framebuffer size (800x480, 16bpp) | N/A | ~115KB | 750KB | 1.5MB + rendering blocks | 1.5MB |
| Relative performance potential | Low | Low | Medium | High with external RAM | High |
| Performance overhead | Limited by smaller block updates and possible SPI interface transfer rate | Limited by repeated redrawing and display updates | Limited display update and render time | Copies rendered blocks to framebuffers using DMA | N/A |
| Minimum render time to avoid tearing | Depends on display interface | 16ms; 4ms per quarter | 16-32ms | N/A | N/A |
| Tearing risk | Low to high (low on static UIs); tearing less visible | High; complex UI development, tearing highly visible | Medium; animations limited by render time | Low; FPS drop with long render times | Low; FPS drop with long render times |
| UI implementation complexity | Medium-high | High | Medium | Medium; requires DMA configuration | Low |
| Framebuffer placement | Internal SRAM | Internal SRAM | Internal or external RAM | Framebuffers in internal or external RAM; rendering blocks in internal RAM | Internal or external RAM |
| MCU load impact | Low | High | Low | Low | Low |
| Standard use case | Normally smaller displays with GRAM. Entry-level graphics for MCUs without graphics accelerators. | Normally larger resolution displays, decreasing RAM need. "Framebuffer" placed in SRAM. Only used when RAM for a full framebuffer is not available. | Normally medium-sized display with a static UI. Can be placed internally or externally. Move to double if FPS is too low. | For large displays with external RAM, reducing external memory access overhead. | For medium to large displays without GRAM. Enables more animations and full-screen transitions. |

### Tearing
Tearing is a visual artifact on the display where pixel data from two
frames are shown in one screen draw, e.g. the screen has half of an
old frame and half of a current one, with a clean horizontal split
across (the tear). The location of the tear varies according to
timing, it usually jumps all over the place, which can be distracting.

### UI Performance

In the general [Performance](performance.md) article, you will be
introduced to aspects of UI performance, which covers how the
individual UI components and there structure impacts performance. In
the context of framebuffer strategy we think of:
- High performance, as UIs that uses multiple complex UI components/animations, e.g. Texture Mappers, SVGs, screen transitions
- Moderate performance, as UIs that uses few complex UI components/animations
- Low performance, as UIs that uses no complex UI components/animations

> **Note:** The above examples are not definitive. Keep in mind that the UI performance depend on your hardware and UI design.

### Glossary

The following terms are used to describe the different framebuffer strategies.

- **Display Controller (DC)** - The hardware that reads pixels from memory. The display controller is continuously reading the memory containing pixels. The line currently being read is sometimes referred to as the *scanline*.
- **Display Transfer (DT)** - The hardware responsible of transferring pixels from framebuffer memory to GRAM (e.g. DMA with SPI or FMC). The transfer is only initiated by the MCU when required. The line currently being transferred is sometimes referred to as the *transferline*.
- **Framebuffer Write (W)** - The rendering of pixels to the framebuffer.

### Displays without GRAM
The following demonstrates the working concept of framebuffer
strategies on displays without GRAM. Common for all strategies are the
use of a Display Controller which continuously reads pixel data
directly from a framebuffer.

#### Double Buffering Strategy

Having two framebuffers allows rendering of the next frame into one
framebuffer while the Display Controller scans the other framebuffer.
Render time of the next frame is unrestricted by the Display
Controller. Swapping framebuffers is blocked until the next frame is
ready, meaning no risk of tearing because the Display Controller just
scans the current framebuffer once again. The framebuffers are swapped
after the Display Controller has scanned the entire framebuffer and
the rendering is complete.

*(Figure: Double Buffering Strategy Concept)*

#### Hybrid Double Buffering Strategy

The hybrid double buffer strategy extends the double buffer strategy. It uses two full framebuffers and a few smaller buffers in internal RAM.
As with the double buffer strategy the first framebuffer is free for rendering while the display controller is reading the second framebuffer.
All rendering is performed in small steps into the small buffers. When rendering of a block is complete, the block is copied to the external framebuffer using a DMA operation.
When a block has been copied to the external framebuffer, it will be reused for more rendering.

*(Figure: Hybrid Double Buffering Strategy Concept)*

There are two benefits to this strategy: Performance and external RAM access patterns.
Performance can be better because it is faster to read and write the internal RAM than external RAM.
But the gain of using internal RAM must cover the extra cost of copying the block to external framebuffer.
The following examples compare the memory operations required by the hybrid and double buffer strategies:

| Rendering operation | Double Buffering | Hybrid Double Buffering |
|---------------------|------------------|-------------------------|
| Render a single color | One write to external RAM | Write to internal RAM, then one DMA write to external RAM |
| Render a color and blend another color over it | Write color 1, then read, blend, and write the result twice in external RAM: **1 read + 2 writes** | Read and write in internal RAM, then one DMA write to external RAM |

Depending on the relative performance of the external RAM versus the internal RAM, the hybrid strategy can improve performance.

The second benefit comes from always using a DMA for writing to the external framebuffers. When copying the completed blocks the DMA will issue burst writes to the external RAM when possible.
This reduces the contention on the memory bus.
The result is that more bandwidth is available for the LTDC and lowers the likelyhood of LTDC underrun errors.

A given system may therefore be able to run a more advanced UI or use a larger resolution using the hybrid double buffer strategy.

> **Note:** See the [Hybrid Buffering scenario](../development/touchgfx-hal-development/scenarios/scenarios-hybrid-buffering.md) for information about configuring the DMA for Hybrid Double Buffering.

#### Single Buffering Strategy

Having one framebuffer allows rendering of the next frame into the
same framebuffer as the Display Controller scans from. Render time of
the next frame is restricted by the Display Controller. The Display
Controller scans continuously, so if writing to the framebuffer takes
too long, the Display Controller will collide (catch up) with the
writing area and tearing will occur. This is caused by rendering
complex UI components.

*(Figure: Single Buffering Strategy Concept)*

#### Partial Buffering Strategy

A single partial framebuffer block is used to emulate a full size
framebuffer through a Memory Management Unit (MMU). Therefore this
strategy is also known as *Emulated Framebuffer Strategy*.

The partial block acts as a sliding window moving down through the
emulated framebuffer, with the phase and speed of the Display
Controller.

Having a partial framebuffer block only allows rendering of a small
portion of the next frame, because the block is reused multiple times
to render the current frame. The reuse of the partial block results in
a large number of small rendering operations, which result in higher
CPU load. Render time of the next frame is restricted by the Display
Controller and the partial block size. The Display Controller scans
continuously, so if writing to the partial framebuffer block takes too
long for any given region of the emulated framebuffer, the Display
Controller will collide (catch up) with the writing area and tearing
will occur. This is caused by rendering complex UI components.
Compared to the Single Buffering Strategy the risk of tearing is
higher because the working area of the Display Controller and
framebuffer rendering is much smaller.

*(Figure: Partial Buffering Strategy Concept)*

> **Note:** This strategy is only available on MCUs with a [STM32 Chrom-GRC (GFXMMU)](https://www.st.com/resource/en/application_note/an5051-graphic-memory-optimization-with-stm32-chromgrc-stmicroelectronics.pdf)

### Displays with GRAM
The following demonstrates the working concept of framebuffer
strategies on GRAM displays. Common for all strategies are the use of
a Display Interface used for transferring pixel data from a
framebuffer to the GRAM on the display.

#### Double Buffering Strategy
Having two framebuffers allows rendering of the next frame into one
framebuffer while the pixels are transferred to GRAM from the other.
Render time of the next frame is unrestricted by the Display Transfer.
Display transfers are only initiated when the next frame is ready,
meaning no risk of tearing because the Display Controller just scans
what is already in GRAM. The framebuffers are swapped after the
display transfer and the rendering is complete.

*(Figure: Double Buffering Strategy Concept)*

#### Hybrid Double Buffering Strategy

The hybrid double buffering strategy also works with displays with GRAM.
It interacts with the display as the double buffering strategy.
The only difference is how the framebuffer is updated. See the description the [hybrid double buffering strategy](#display-without-gram-hybrid-double-buffering) above.

#### Single Buffering Strategy

Having one framebuffer allows rendering of the next frame into the
same framebuffer where pixels are transferred to GRAM. Render time of
the next frame is restricted by the Display Transfer bandwidth.
Display transfers are only initiated when the next frame is ready,
meaning no risk of tearing because the Display Controller just scans
what is already in GRAM. Rendering of the next frame cannot complete
before the corresponding area to update has been transferred to GRAM.

*(Figure: Single Buffering Strategy Concept)*

#### Partial Buffering Strategy

One or more partial framebuffer blocks are used to emulate a full size
framebuffer.

The partial blocks are reused to render all parts of the current frame
that needs to be updated. When a block is rendered it can be
transferred to GRAM and used for subsequent rendering.

To minimize the risk of tearing we strive to have the largest margin
between GRAM being updated by the Display Transfer and the Display
Controller scanline. This is done be having the transferline behind
the scanline, which means that we can only render the current frame
and not begin rendering the next frame. Render time of the current
frame depends on the number of partial blocks defined and the time it
takes to transfer each block. This means that we are allowed to render
a block that is ahead of the Display Controller scanline if a block is
available. If rendering and transferring of all the dirty areas of the
current frame takes longer than the Display Controller its scanline
can wrap around and catch the transferline, resulting in tearing. This
is caused by rendering complex UI components and/or transferring too
many pixels.

*(Figure: Partial Buffering Strategy Concept)*

### Getting Started with Framebuffer Strategies
In the following section we will show common hardware setups and
point to scenarios on how to use framebuffer strategies on various
hardware setups.

**Further reading:**
See article [Buffering Strategies & Location](../development/touchgfx-hal-development/generator-how-to/touchgfx-al-configuration/display.md#buffering-strategies) on how to configure a framebuffer strategy through the TouchGFX Generator.

#### Displays with GRAM
This display type has a dedicated RAM buffer with the same size as the
display, i.e. a full size framebuffer.

*(Figure: Display with GRAM)*

The interfaces for this type of display are:
- FMC
- SPI
- DSI (Command Mode)

Scenarios demonstrating the use of these interfaces can be found here:
- [FMC Display Interface](../development/touchgfx-hal-development/scenarios/scenarios-fmc.md)
- [SPI Display Interface](../development/touchgfx-hal-development/scenarios/scenarios-spi.md)
- [DSI (Command Mode) Display Interface](../development/touchgfx-hal-development/scenarios/scenarios-dsi-command-mode.md)

#### Displays without GRAM
This display type doesn't have a dedicated RAM buffer.

*(Figure: Display without GRAM)*

The interfaces for this type of display are:
- LTDC
- DSI (Video Mode)

Scenarios demonstrating the use of these interfaces can be found here:
- [LTDC Display Interface](../development/touchgfx-hal-development/scenarios/scenarios-ltdc-parallel-rgb.md)
- [MIPI-DSI Video Mode](../development/touchgfx-hal-development/scenarios/scenarios-dsi-video-mode.md)

**Further reading:**
The [STM32 LTDC](https://www.st.com/content/ccc/resource/technical/document/application_note/group0/25/ca/f9/b4/ae/fc/4e/1e/DM00287603/files/DM00287603.pdf/jcr:content/translations/en.DM00287603.pdf) display controller document has further details on framebuffers.
