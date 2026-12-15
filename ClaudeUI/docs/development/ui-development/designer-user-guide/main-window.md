# Main Window

The Main Window of TouchGFX Designer consists of a [Navigation Bar](#navigation-bar), [Command Buttons](#commands), [Notification Bar](#notification-bar), and [Detailed log](#detailed-log).
The Main Window forms a frame around the 'View' *(The 'View' area, is the area that has been blurred in the image below)*

*(Figure: Main window of TouchGFX Designer)*

## Navigation Bar

In TouchGFX Designer, navigation is done through the Navigation Bar (see image below), here the View can be changed to one of the following views:

* [Canvas](canvas-view.md) used for drag and drop application building.
* [Images](images-view.md) used for management of the images used in a project.
* [Texts](texts-view.md) used for management of texts and typographies in a project.
* [Config](config-view.md) used for configuration of various settings for a project.

Furthermore you can easily browse the code by clicking **Files**, which will open the project directory in a new File Explorer window.

*(Figure: Navigation bar in TouchGFX Designer)*

## Commands

In the Commands section of TouchGFX Designer three buttons can be found: 'Generate Code', 'Run Simulator' and 'Run Target'. *(See image below).*
These buttons each execute a combination of commands.

*(Figure: Command buttons in TouchGFX Designer)*

The commands these buttons execute can be overwritten in the [Build](config-view.md#build) section in Config.

### Generate Code

The Generate Code command triggers a complete code generation, then executes following commands:

* Generate Assets Command
* Post Generate Command
* Post Generate Target Command

### Run Simulator

The Run Simulator command triggers a complete code generation, then executes the following commands:

* Generate Assets Command
* Post Generate Command
* Compile Simulator Command
* Run Simulator command

The Run Simulator command can also be triggered by pressing `F5`

### Program and Run Target

The Program and Run Target command triggers a complete code generation, then executes following commands:

* Generate Assets Command
* Post Generate Command
* Generate Target Command
* Compile Target Command
* Flash Target Command

The Program and Run Target command can also be triggered by pressing `F6`

The Generate Code command can also be triggered by pressing `F4`

#### Program Internal Flash and Run Target

If the [Flash Target Internal Command](config-view.md#flash-target-internal-command) is enabled, the 'Program and Run Target' button will change appearance:

This will give the option to run the target in 'Program Internal Flash mode':

If the 'Program Internal Flash' option is selected, the 'Program and Run Target' button will now execute the command specified in [Flash Target Internal Command](config-view.md#flash-target-internal-command) which is used to optimize flash times.

**Further reading:**
Read more about how to use Internal Flashing to improve flash times [here](../working-with-touchgfx/compiling-and-flashing.md).

## Notification Bar
The Notification Bar at the bottom of the Main Window, shows the status of the current command being run. If a command fails, the text in the bar will turn red and an error icon will be displayed along with the command that failed.
Commands that succeed will first turn green and then will be cleared from the Notification Bar, whereas commands that fail will continue to be displayed until another command is started.

*(Video: Notification bar success in TouchGFX Designer)*

*(Video: Notification bar failed in TouchGFX Designer)*

## Detailed Log

Pressing anywhere on the Notification Bar opens a window showing the full log of the last command that was run by TouchGFX Designer. The output of a command will stream into this window *(See GIF below)*, the window can also be undocked/docked from the Main Window, by pressing the undock/dock icon in the top right corner of the Detailed Log window.

The Detailed Log window can also be toggled with `CTRL + L`

*(Video: Detailed log in TouchGFX Designer)*

## Update Banner

This banner is used to inform our users of important updates such as new TouchGFX versions. To dismiss it, press the X button on the right side of the banner. The banner will not show the dismissed update again.

## Theme

TouchGFX Designer supports a Light and Dark theme (see images below). You can switch the theme to your liking in the [File Menu](file-menu.md#project-file-menu-file).

*(Figure: TouchGFX Designer Light Theme)*

*(Figure: TouchGFX Designer Dark Theme)*
