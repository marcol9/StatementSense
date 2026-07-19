# Editorial Mint Design System

### 1. Overview & Creative North Star
**Creative North Star: The Financial Sanctuary**
Editorial Mint is a design system that treats financial data with the reverence of a high-end lifestyle magazine. It rejects the cold, sterile aesthetic of traditional fintech in favor of a "Sanctuary" experience—one that feels calm, organized, and curated. The system utilizes wide margins, intentional white space, and a sophisticated serif-like approach to a modern sans-serif typeface to create a sense of digital mindfulness.

### 2. Colors
The palette is grounded in botanical greens and deep oceanic blues, providing a soothing environment for financial management.

- **Primary Role:** A deep pine green (`#006b64`) used for brand identity and primary actions.
- **Secondary & Tertiary:** Used sparingly for categorization (e.g., lifestyle, dining) to maintain a tonal rather than chaotic look.
- **The "No-Line" Rule:** Division of content is achieved through background shifts (e.g., `surface-container-low` to `surface-container-lowest`) rather than 1px borders. If a boundary is essential, use a 5% opacity `primary` color fill.
- **Surface Hierarchy & Nesting:** Depth is created by placing `surface-container-lowest` (#ffffff) cards on a `background` (#f6faf8) or `surface-container-low` (#eef5f3) base. 
- **Glass & Gradient:** Top navigation and mobile bars utilize a 70% opacity backdrop blur to maintain contact with the content layer below.

### 3. Typography
The system exclusively uses **Manrope**, leveraging its variable weights to create a "Display" vs. "Functional" rhythm.

- **Display (3rem / 48px):** Used for large, personal welcomes. Extra-bold with tight tracking.
- **Headline (1.5rem / 24px):** Bold and authoritative for card titles.
- **Title (1.125rem / 18px):** Used for the brand header and section intros.
- **Body (1rem / 16px):** Highly legible, used for descriptive insights.
- **Label & Small (0.875rem / 14px & 10px):** Bold, uppercase, and tracked out (0.05em) for category headers and meta-data.

### 4. Elevation & Depth
Elevation is conveyed through "Tonal Layering" rather than harsh drop shadows.

- **The Layering Principle:** Use `surface-container-lowest` for primary interactive cards to make them "float" naturally against the `surface-container-low` background.
- **Ambient Shadows:** The system uses `shadow-sm` (subtle, wide-spread) for cards and `shadow-lg` only for high-priority floating action buttons.
- **Glassmorphism:** Navigation bars use a 70% transparency with a `backdrop-blur-md` effect to create a sense of light passing through a translucent sanctuary.

### 5. Components
- **Buttons:** Primary buttons are large, rounded-xl (0.75rem), and use the `primary` fill. Hover states should include a subtle scale-down (0.98) to simulate physical "pressing."
- **Cards:** Defined by a 2rem (`rounded-[2rem]`) corner radius. This extreme roundedness softens the data and removes the "grid-like" feel of spreadsheets.
- **Progress Bars:** Use a gradient from `primary` to `primary-fixed-dim` to show growth and momentum.
- **Icons:** Use Material Symbols with a light weight (200-400) to match the elegant typography.

### 6. Do's and Don'ts
- **Do:** Use asymmetrical layouts, such as the "Welcome Hero," where the text is offset by a small, floating insight card.
- **Do:** Use uppercase labels with high letter-spacing for non-content text.
- **Don't:** Use solid black (#000000). Always use `on-surface` (#2a3433) for text to maintain a soft, ink-on-paper feel.
- **Don't:** Use sharp 90-degree corners. Everything in the "Sanctuary" must be rounded and approachable.