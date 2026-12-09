# Frontend Design System

## Identity

CleanText Studio uses a calm teal accent, cool neutral surfaces, and typography that makes documents and controls easy to scan. The visual hierarchy favors the editing canvas, clear source/result relationships, and compact tools. The system is shared by browser and desktop React views while allowing platform-specific file and window behavior.

## Tokens

| Token family | Initial values |
|---|---|
| Spacing | 4, 8, 12, 16, 24, 32 px |
| Controls | Compact 30 px, standard 36 px, large 42 px |
| Radius | 4, 7, 10, 14, 18 px |
| Icons | 14, 18, 22 px, Lucide stroke defaults |
| Motion | 120, 160, 200 ms, disabled or reduced by system preference |
| Responsive widths | 420, 640, 900, 1200 px |
| Typography | UI uses system/Segoe UI and Inter fallbacks. Editors use system monospace fallback. |

Initial light palette uses canvas `#f2f5f7`, surface `#ffffff`, alternate surface `#f7f9fa`, ink `#23313a`, muted text `#667984`, border `#dde5e9`, and accent `#2d737c`. Dark palette uses canvas `#161c20`, surface `#222b30`, alternate surface `#29343a`, ink `#e6eeed`, muted text `#a8b7b8`, border `#39474d`, and accent `#85d0c6`. Semantic success, warning, error, info, focus, pressed, hover, selected, and disabled tokens must be explicit in both palettes.

These are implementation starting points. Contrast and visual review determine final values. Do not derive Dark by automatic inversion.

## Component rules

- Buttons, icon buttons, fields, text areas, selects, checkboxes, radios, switches, sliders, tooltips, dropdowns, popovers, dialogs, toast notifications, tabs, sidebar, toolbar, status bar, progress, file queue, empty/error/loading states, settings sections, and editor panels use shared primitives.
- Radix primitives provide accessible keyboard and focus behavior. CleanText wrappers own labels, variants, sizes, spacing, and localized accessible names.
- Every interactive control exposes hover, focus-visible, pressed, disabled, and loading states where applicable.
- Use borders to group related controls and reserve card surfaces for workspaces or meaningful sections. Keep the editing surface visually dominant.
- Icons use Lucide React, one stroke family, and consistent dimensions. Decorative icons are hidden from assistive technology.
- Motion does not delay input, resize, or navigation. Respect `prefers-reduced-motion` and offer immediate state changes.

## Layout and responsive behavior

Desktop uses a collapsible primary navigation, compact toolbar, resizable editor/result workspace, optional inspector, and narrow status bar. At tablet widths, the inspector becomes a dismissible overlay. At mobile widths, source/result become switchable tabs, action targets remain touch-sized, and the editor retains most of the vertical space.

Textareas use `dir="auto"`. The document shell uses the selected locale direction. Layout-critical icons and navigation positions must be reviewed in Arabic RTL rather than relying on text direction alone.

## Themes and accessibility

Theme preference values are `system`, `light`, and `dark`. System follows `prefers-color-scheme` and updates while open. Persist only the preference, never a snapshot of resolved colors.

Target WCAG AA contrast for text and control boundaries. Maintain visible focus, labeled controls, logical tab order, keyboard-operable menus, Escape dismissal, non-color status cues, zoom support, and screen-reader announcements for processing state and errors. Validate with automated contrast checks and real browser keyboard flows.

## Implementation notes

Tailwind CSS 4 utilities compose layout. CSS custom properties define semantic tokens. Motion is used only for brief workspace transitions. Zustand is not a design-system dependency. Reusable components should remain small, typed, and owned by the repository instead of importing a full default dashboard template.
