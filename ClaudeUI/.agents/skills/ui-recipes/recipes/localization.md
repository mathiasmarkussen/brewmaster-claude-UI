# Localization: languages, right-to-left and number formats

This recipe builds on [basic-app.md](basic-app.md). It adds English, German and Arabic, and a language selector on the Settings screen. In Arabic the layout is mirrored, and numbers use Arabic-Indic digits and the Arabic decimal separator `٫`. In German the decimal separator is `,`.

**Contents:** 1. Font · 2. Texts and typographies · 3. Settings screen · 4. Number formatting · 5. Mirroring · 6. View code · 7. Check it.

The recipe covers:

- an Arabic font that ships with this skill;
- per-language typographies and texts that look the same in every language;
- switching language at run time;
- mirroring a left-to-right layout;
- language-aware number formatting.

See the `editing-texts` skill for the texts.xml rules. This recipe does not repeat them.

## 1. Font

Copy `fonts/NotoSansArabic-Regular.ttf` from this skill's folder to `assets/fonts/`. Also copy `fonts/OFL.txt` to `assets/fonts/NotoSansArabic-OFL.txt`; the SIL Open Font License requires the licence to ship with the font.

The font covers Arabic letters, Latin digits, Arabic-Indic digits (U+0660–U+0669), `٫`, `،`, `؟`, space and `. , - :`. It has no Latin letters and no `+`, `?`, `°` or `%`. Texts that use those characters in Arabic need another typography; see section 2.

## 2. Texts and typographies

Replace `<Languages>`, the `Group1` texts and `<Typographies>` in `assets/texts/texts.xml`:

```xml
<Languages>
  <Language Id="GB" />
  <Language Id="DE" />
  <Language Id="AR" />
</Languages>
<Texts>
  <TextGroup Id="Group1">
    <Text Id="MainTitle" Alignment="Left" TypographyId="Heading">
      <Translation Language="GB">Pool</Translation>
      <Translation Language="DE">Pool</Translation>
      <Translation Language="AR" Alignment="Right">المسبح</Translation>
    </Text>
    <Text Id="SettingsTitle" Alignment="Left" TypographyId="Heading">
      <Translation Language="GB">Settings</Translation>
      <Translation Language="DE">Einstellungen</Translation>
      <Translation Language="AR" Alignment="Right">الإعدادات</Translation>
    </Text>
    <Text Id="SettingsButton" Alignment="Center" TypographyId="Default">
      <Translation Language="GB">Settings</Translation>
      <Translation Language="DE">Einstellungen</Translation>
      <Translation Language="AR">الإعدادات</Translation>
    </Text>
    <Text Id="Back" Alignment="Center" TypographyId="Default">
      <Translation Language="GB">Back</Translation>
      <Translation Language="DE">Zurück</Translation>
      <Translation Language="AR">رجوع</Translation>
    </Text>
    <Text Id="Measured" Alignment="Left" TypographyId="Default">
      <Translation Language="GB">Water: &lt;value&gt;</Translation>
      <Translation Language="DE">Wasser: &lt;value&gt;</Translation>
      <Translation Language="AR" Alignment="Right">الماء: &lt;value&gt;</Translation>
    </Text>
    <Text Id="Simulated" Alignment="Left" TypographyId="Small">
      <Translation Language="GB">Simulated data, no sensor connected</Translation>
      <Translation Language="DE">Simulierte Daten, kein Sensor angeschlossen</Translation>
      <Translation Language="AR" Alignment="Right">بيانات محاكاة، لا يوجد مستشعر متصل</Translation>
    </Text>
    <Text Id="TargetLabel" Alignment="Center" TypographyId="Default">
      <Translation Language="GB">Target</Translation>
      <Translation Language="DE">Sollwert</Translation>
      <Translation Language="AR">الهدف</Translation>
    </Text>
    <Text Id="BigValue" Alignment="Center" TypographyId="Large">
      <Translation Language="GB">&lt;value&gt;</Translation>
      <Translation Language="DE">&lt;value&gt;</Translation>
      <Translation Language="AR">&lt;value&gt;</Translation>
    </Text>
    <Text Id="Minus" Alignment="Center" TypographyId="Latin">
      <Translation Language="GB">-</Translation>
      <Translation Language="DE">-</Translation>
      <Translation Language="AR">-</Translation>
    </Text>
    <Text Id="Plus" Alignment="Center" TypographyId="Latin">
      <Translation Language="GB">+</Translation>
      <Translation Language="DE">+</Translation>
      <Translation Language="AR">+</Translation>
    </Text>
    <Text Id="UnitLabel" Alignment="Left" TypographyId="Default">
      <Translation Language="GB">Unit</Translation>
      <Translation Language="DE">Einheit</Translation>
      <Translation Language="AR" Alignment="Right">الوحدة</Translation>
    </Text>
    <Text Id="Celsius" Alignment="Center" TypographyId="Default">
      <Translation Language="GB">Celsius</Translation>
      <Translation Language="DE">Celsius</Translation>
      <Translation Language="AR">مئوية</Translation>
    </Text>
    <Text Id="Fahrenheit" Alignment="Center" TypographyId="Default">
      <Translation Language="GB">Fahrenheit</Translation>
      <Translation Language="DE">Fahrenheit</Translation>
      <Translation Language="AR">فهرنهايت</Translation>
    </Text>
    <Text Id="UnitC" Alignment="Left" TypographyId="Default">
      <Translation Language="GB">C</Translation>
      <Translation Language="DE">C</Translation>
      <Translation Language="AR">م</Translation>
    </Text>
    <Text Id="UnitF" Alignment="Left" TypographyId="Default">
      <Translation Language="GB">F</Translation>
      <Translation Language="DE">F</Translation>
      <Translation Language="AR">ف</Translation>
    </Text>
    <Text Id="LanguageLabel" Alignment="Left" TypographyId="Default">
      <Translation Language="GB">Language</Translation>
      <Translation Language="DE">Sprache</Translation>
      <Translation Language="AR" Alignment="Right">اللغة</Translation>
    </Text>
    <Text Id="English" Alignment="Center" TypographyId="Latin">
      <Translation Language="GB">English</Translation>
      <Translation Language="DE">English</Translation>
      <Translation Language="AR">English</Translation>
    </Text>
    <Text Id="Deutsch" Alignment="Center" TypographyId="Latin">
      <Translation Language="GB">Deutsch</Translation>
      <Translation Language="DE">Deutsch</Translation>
      <Translation Language="AR">Deutsch</Translation>
    </Text>
    <Text Id="Arabic" Alignment="Center" TypographyId="ArabicName">
      <Translation Language="GB">العربية</Translation>
      <Translation Language="DE">العربية</Translation>
      <Translation Language="AR">العربية</Translation>
    </Text>
  </TextGroup>
</Texts>
<Typographies>
  <Typography Id="Default" Font="verdana.ttf" Size="21" Bpp="4" IsVector="no" Direction="LTR" FallbackCharacter="?" WildcardCharacterRanges="0-9" WildcardCharacters=" .,-CF">
    <LanguageSetting Language="AR" Font="NotoSansArabic-Regular.ttf" Size="21" Bpp="4" IsVector="no" Direction="RTL" WildcardCharacterRanges="0x660-0x669" WildcardCharacters=" ٫-مف" />
  </Typography>
  <Typography Id="Large" Font="verdana.ttf" Size="57" Bpp="4" IsVector="no" Direction="LTR" FallbackCharacter="?" WildcardCharacterRanges="0-9" WildcardCharacters=" .,-CF">
    <LanguageSetting Language="AR" Font="NotoSansArabic-Regular.ttf" Size="57" Bpp="4" IsVector="no" Direction="RTL" WildcardCharacterRanges="0x660-0x669" WildcardCharacters=" ٫-مف" />
  </Typography>
  <Typography Id="Small" Font="verdana.ttf" Size="16" Bpp="4" IsVector="no" Direction="LTR" FallbackCharacter="?">
    <LanguageSetting Language="AR" Font="NotoSansArabic-Regular.ttf" Size="16" Bpp="4" IsVector="no" Direction="RTL" />
  </Typography>
  <Typography Id="Heading" Font="verdanab.ttf" Size="34" Bpp="4" IsVector="no" Direction="LTR" FallbackCharacter="?">
    <LanguageSetting Language="AR" Font="NotoSansArabic-Regular.ttf" Size="34" Bpp="4" IsVector="no" Direction="RTL" />
  </Typography>
  <Typography Id="Latin" Font="verdana.ttf" Size="21" Bpp="4" IsVector="no" Direction="LTR" FallbackCharacter="?" />
  <Typography Id="ArabicName" Font="NotoSansArabic-Regular.ttf" Size="21" Bpp="4" IsVector="no" Direction="RTL" />
</Typographies>
```

Notes:

- **Wildcard characters per language.** Each `LanguageSetting` has its own wildcard characters. They must list exactly what the formatting code writes in that language: Arabic-Indic digits, `٫` and the unit letters `م` and `ف`.
- **Text in the same form in every language.** `+`, `-`, "English", "Deutsch" and "العربية" look the same in every language. They use `Latin` or `ArabicName`, which have no `LanguageSetting`, so no language swaps their font.
- **Units are texts.** The unit symbols `UnitC` and `UnitF` are texts, so they can be translated. The code reads them with `TypedText(T_UNITC).getText()`.
- **Font heights.** At the same `Size`, Noto Sans Arabic is taller than Verdana: 21 gives 30 px against 25 px. Size TextAreas for the tallest font. A FlexButton text `Y` is the same for every language, so compute it ("Placing text" in the `edit-touchgfx-file` skill) for each font and choose a value between them.

## 3. Settings screen

Make these changes to the basic-app screens:

- In both screens, set the TextArea heights to the Noto heights:
  - `title`: 48;
  - `measuredValue`, `targetLabel` and `unitLabel`: 30;
  - `simulatedNote`: 23;
  - `targetValue`: 80.
- Add these components to the Settings screen. They use the same styles as the unit buttons.

```json
{ "Type": "TextArea", "Name": "languageLabel", "X": 32, "Y": 276, "Width": 300, "Height": 30, "TextId": "LanguageLabel", "TextRotation": "0", "Color": { "Red": 166, "Green": 198, "Blue": 214 } },
{
  "Type": "FlexButton", "Name": "englishButton", "X": 32, "Y": 316, "Width": 200, "Height": 56,
  "ButtonTrigger": { "Type": "ClickButtonTrigger" },
  "ButtonStyles": [
    { "Type": "TextButtonStyle", "Y": 15, "TextId": "English", "TextRotation": "0", "ColorReleased": { "Red": 245, "Green": 251, "Blue": 255 }, "ColorPressed": { "Red": 245, "Green": 251, "Blue": 255 } },
    { "Type": "BoxWithBorderButtonStyle", "Width": 200, "Height": 56, "LockToFlexButtonSize": true, "ColorReleased": { "Red": 25, "Green": 66, "Blue": 88 }, "ColorPressed": { "Red": 30, "Green": 110, "Blue": 134 } }
  ]
},
{
  "Type": "FlexButton", "Name": "germanButton", "X": 252, "Y": 316, "Width": 200, "Height": 56,
  "ButtonTrigger": { "Type": "ClickButtonTrigger" },
  "ButtonStyles": [
    { "Type": "TextButtonStyle", "Y": 15, "TextId": "Deutsch", "TextRotation": "0", "ColorReleased": { "Red": 245, "Green": 251, "Blue": 255 }, "ColorPressed": { "Red": 245, "Green": 251, "Blue": 255 } },
    { "Type": "BoxWithBorderButtonStyle", "Width": 200, "Height": 56, "LockToFlexButtonSize": true, "ColorReleased": { "Red": 25, "Green": 66, "Blue": 88 }, "ColorPressed": { "Red": 30, "Green": 110, "Blue": 134 } }
  ]
},
{
  "Type": "FlexButton", "Name": "arabicButton", "X": 472, "Y": 316, "Width": 200, "Height": 56,
  "ButtonTrigger": { "Type": "ClickButtonTrigger" },
  "ButtonStyles": [
    { "Type": "TextButtonStyle", "Y": 15, "TextId": "Arabic", "TextRotation": "0", "ColorReleased": { "Red": 245, "Green": 251, "Blue": 255 }, "ColorPressed": { "Red": 245, "Green": 251, "Blue": 255 } },
    { "Type": "BoxWithBorderButtonStyle", "Width": 200, "Height": 56, "LockToFlexButtonSize": true, "ColorReleased": { "Red": 25, "Green": 66, "Blue": 88 }, "ColorPressed": { "Red": 30, "Green": 110, "Blue": 134 } }
  ]
},
{ "Type": "Box", "Name": "languageSelected", "X": 32, "Y": 376, "Width": 200, "Height": 4, "Color": { "Red": 66, "Green": 226, "Blue": 200 } }
```

- Add these interactions:

```json
{ "InteractionName": "ChooseEnglish", "Trigger": { "Type": "TriggerClicked", "TriggerComponent": "englishButton" }, "Action": { "Type": "ActionCustom", "FunctionName": "chooseEnglish" } },
{ "InteractionName": "ChooseGerman", "Trigger": { "Type": "TriggerClicked", "TriggerComponent": "germanButton" }, "Action": { "Type": "ActionCustom", "FunctionName": "chooseGerman" } },
{ "InteractionName": "ChooseArabic", "Trigger": { "Type": "TriggerClicked", "TriggerComponent": "arabicButton" }, "Action": { "Type": "ActionCustom", "FunctionName": "chooseArabic" } }
```

## 4. Number formatting

Replace `formatTemperature` in `gui/include/gui/common/Temperature.hpp`. TouchGFX never localizes numbers, so the code chooses the decimal separator, the digits and the unit for each language.

```cpp
#ifndef TEMPERATURE_HPP
#define TEMPERATURE_HPP

#include <gui/model/Model.hpp>
#include <texts/TextKeysAndLanguages.hpp>
#include <touchgfx/Texts.hpp>
#include <touchgfx/TypedText.hpp>
#include <touchgfx/Unicode.hpp>

inline void formatTemperature(touchgfx::Unicode::UnicodeChar* buffer, uint16_t size, int16_t tenthsCelsius, Model::Unit unit)
{
    int32_t tenths = unit == Model::Fahrenheit ? tenthsCelsius * 9 / 5 + 320 : tenthsCelsius;
    const bool negative = tenths < 0;
    if (negative)
    {
        tenths = -tenths;
    }
    const touchgfx::LanguageId language = touchgfx::Texts::getLanguage();
    const touchgfx::Unicode::UnicodeChar separator = language == GB ? '.' : (language == AR ? 0x066B : ',');
    const touchgfx::Unicode::UnicodeChar* symbol = touchgfx::TypedText(unit == Model::Fahrenheit ? T_UNITF : T_UNITC).getText();
    touchgfx::Unicode::snprintf(buffer, size, negative ? "-%d%c%d %s" : "%d%c%d %s",
                                static_cast<int>(tenths / 10), separator, static_cast<int>(tenths % 10), symbol);
    if (language == AR)
    {
        // Arabic-Indic digits. TouchGFX never converts digits by itself.
        for (touchgfx::Unicode::UnicodeChar* c = buffer; *c != 0; c++)
        {
            if (*c >= '0' && *c <= '9')
            {
                *c = *c - '0' + 0x0660;
            }
        }
    }
}

#endif // TEMPERATURE_HPP
```

`%c` takes any `UnicodeChar`, and `%s` takes a `UnicodeChar` string such as the result of `getText()`.

## 5. Mirroring

`gui/include/gui/common/Layout.hpp`:

```cpp
#ifndef LAYOUT_HPP
#define LAYOUT_HPP

#include <texts/TextKeysAndLanguages.hpp>
#include <touchgfx/Callback.hpp>
#include <touchgfx/Texts.hpp>
#include <touchgfx/containers/Container.hpp>

inline bool isRightToLeft()
{
    return touchgfx::Texts::getLanguage() == AR;
}

// Mirrors the x position of every direct child of a container, so a left-to-right layout reads right to left.
class MirrorLayout
{
public:
    explicit MirrorLayout(touchgfx::Container& c)
        : container(c), callback(this, &MirrorLayout::mirror)
    {
    }

    void apply()
    {
        container.forEachChild(&callback);
    }

private:
    void mirror(touchgfx::Drawable& d)
    {
        d.setX(container.getWidth() - d.getX() - d.getWidth());
    }

    touchgfx::Container& container;
    touchgfx::Callback<MirrorLayout, touchgfx::Drawable&> callback;
};

#endif // LAYOUT_HPP
```

Mirroring moves widgets but does not change what is inside them. Text inside a mirrored TextArea follows the translation's `Alignment`. Images are not flipped. Only direct children move, so call `apply()` on each Container whose children should also be mirrored. Mirroring also swaps the `-` and `+` buttons, which matches the reading direction. To keep a widget in place, set its position again after `apply()`.

## 6. View code

`gui/src/main_screen/MainView.cpp`: include `gui/common/Layout.hpp`, and mirror before formatting.

```cpp
void MainView::setupScreen()
{
    MainViewBase::setupScreen();
    if (isRightToLeft())
    {
        MirrorLayout(getRootContainer()).apply();
    }
    updateMeasured();
    updateTarget();
}
```

`gui/include/gui/settings_screen/SettingsView.hpp`: declare `chooseEnglish()`, `chooseGerman()` and `chooseArabic()` as `override` in the protected section. Declare `void showLanguage();` and `void changeLanguage(touchgfx::LanguageId language);` in the private section.

`gui/src/settings_screen/SettingsView.cpp`: add these includes and functions, and replace `setupScreen()`.

```cpp
#include <gui/common/Layout.hpp>
#include <gui/common/FrontendApplication.hpp>
#include <texts/TextKeysAndLanguages.hpp>
#include <touchgfx/Texts.hpp>

void SettingsView::setupScreen()
{
    SettingsViewBase::setupScreen();
    if (isRightToLeft())
    {
        MirrorLayout(getRootContainer()).apply();
    }
    showUnit();
    showLanguage();
}

void SettingsView::chooseEnglish()
{
    changeLanguage(GB);
}

void SettingsView::chooseGerman()
{
    changeLanguage(DE);
}

void SettingsView::chooseArabic()
{
    changeLanguage(AR);
}

void SettingsView::changeLanguage(touchgfx::LanguageId language)
{
    if (language != touchgfx::Texts::getLanguage())
    {
        touchgfx::Texts::setLanguage(language);
        // Reload the screen so that setupScreen() lays it out and formats it for the new language.
        static_cast<FrontendApplication*>(touchgfx::Application::getInstance())->gotoSettingsScreenNoTransition();
    }
}

void SettingsView::showLanguage()
{
    const touchgfx::LanguageId language = touchgfx::Texts::getLanguage();
    const touchgfx::Drawable& selected = language == DE ? static_cast<touchgfx::Drawable&>(germanButton)
                                       : language == AR ? static_cast<touchgfx::Drawable&>(arabicButton)
                                                        : static_cast<touchgfx::Drawable&>(englishButton);
    languageSelected.setX(selected.getX());
}
```

Notes:

- **Reloading the screen.** `Texts::setLanguage()` changes the texts that are drawn next, but it does not mirror the layout or reformat the wildcard buffers. Reloading the screen runs `setupScreen()` again. The `goto` is deferred to the next tick, so calling it from a click handler is safe.
- **The goto function name.** The generated `FrontendApplicationBase` has a `goto<Screen>Screen<Transition>()` function for each screen and transition that interactions use. `gotoSettingsScreenNoTransition` exists because Main opens Settings without a transition. If your interactions use other transitions, call the function that exists.
- **The selection marker** is set after mirroring, so it follows the mirrored button.
- **Persistence.** The language is kept while the application runs and is lost on reset, like the unit. Say so when you report the result.

## 7. Check it

Run `tgfx check`, `tgfx generate` and `tgfx compile --simulator`, then run this session with the `simulator-cli` skill. In Arabic, the screens are mirrored; `click` finds each button at its current, mirrored position.

```
click settingsButton
settle
click germanButton
settle
frame settings_de.png
click backButton
settle
frame main_de.png
click settingsButton
settle
click arabicButton
settle
frame settings_ar.png
click fahrenheitButton
settle
frame settings_ar_f.png
click backButton
settle
frame main_ar_f.png
quit
```

- `settings_de` shows the Settings screen in German (Einstellungen), with Deutsch marked.
- `main_de` shows Wasser: 26,4 C and, under Sollwert, 28,0 C.
- `settings_ar` is mirrored: the title is on the right, Back is on the left, and العربية is marked at the far left.
- `settings_ar_f` has فهرنهايت (Fahrenheit) marked.
- `main_ar_f` is mirrored and shows الماء: ٧٩٫٥ ف and ٨٢٫٤ ف. `+` is on the left and `-` is on the right.
- Look at the Arabic frames to check that the letters are joined and that no text is clipped.

## Further reading

- [Languages and characters](../../../../docs/development/ui-development/touchgfx-engine-features/languages-and-characters.md)
- [Texts and fonts](../../../../docs/development/ui-development/touchgfx-engine-features/texts-and-fonts.md)
- [TextArea](../../../../docs/development/ui-development/ui-components/miscellaneous/text-area.md)
