<?php
/**
 * FILE: wordpress/wp-content/plugins/weam-core/includes/class-weam-seo.php
 * DOES: Gives every public page its own search title and meta description (Task 9.1) and keeps thin pages out of search.
 * HOLDS: An editor override per page (title and description meta box on pages, command cards, connectors and case studies), the default from the
 *       `weam_seo_defaults` filter (the theme's words), a safe fallback built from the page itself, the `<title>` and `<meta name="description">`
 *       output, one canonical link (without query strings), Open Graph and Twitter cards with the 1200x630 picture (its type and alt text, and the locale), the browser bar colour (`theme-color`, the owner's white),
 *       the declared `color-scheme`, the icon, and `noindex` for the
 *       404 page, search results and the case-study list while it has no approved story. robots.txt, the sitemap and llms.txt are in Weam_Discovery.
 */
defined('ABSPATH') || exit;

class Weam_SEO {
    public const TITLE = '_weam_seo_title';
    public const DESC  = '_weam_seo_desc';
    private const TYPES = ['page', 'weam_module', 'weam_integration', 'weam_case_study'];
    private const MAX_TITLE = 70;
    private const MAX_DESC  = 200;
    private const THEME_COLOR = '#F9FBFC';                                 // the owner's white: the page colour, from docs/DESIGN_SYSTEM.md
    private const IMAGE_ALT = 'weam|FinanceOS: stop losing royalty you never see';

    public static function init(): void {
        add_action('add_meta_boxes', [__CLASS__, 'meta_boxes']);
        foreach (self::TYPES as $type) { add_action("save_post_$type", [__CLASS__, 'save'], 10, 2); }
        add_filter('pre_get_document_title', [__CLASS__, 'title'], 20);
        add_action('wp_head', [__CLASS__, 'head'], 1);
        remove_action('wp_head', 'rel_canonical');                         // this class prints the one canonical link (archives included)
    }

    /** The address search engines should treat as the page: no query string, no tracking tags. Empty where no page should be indexed. */
    public static function canonical(): string {
        if (is_404() || is_search()) { return ''; }
        if (is_front_page()) { return home_url('/'); }
        if (is_singular()) {
            $post = get_queried_object();
            return $post instanceof WP_Post ? (string) get_permalink($post) : '';
        }
        if (is_post_type_archive()) {
            $type = get_query_var('post_type');
            return (string) get_post_type_archive_link(is_array($type) ? (string) reset($type) : (string) $type);
        }
        return '';
    }

    /** Absolute address of the share picture (filterable), or '' when the file is not there. */
    public static function image(): string {
        $file = function_exists('get_theme_file_path') ? get_theme_file_path('assets/img/og-default.png') : '';
        return $file !== '' && file_exists($file) ? (string) apply_filters('weam_seo_image', get_theme_file_uri('assets/img/og-default.png')) : '';
    }

    /** Cut at a word boundary, never mid-word, adding nothing (a trailing full stop or "..." in a description reads as an unfinished sentence). */
    public static function shorten(string $text, int $max): string {
        $text = trim((string) preg_replace('/\s+/', ' ', wp_strip_all_tags($text)));
        if (mb_strlen($text) <= $max) { return $text; }
        $cut = mb_substr($text, 0, $max);
        $space = mb_strrpos($cut, ' ');
        return rtrim($space !== false && $space > $max * 0.6 ? mb_substr($cut, 0, $space) : $cut, " ,;:-");
    }

    /** @return array{title:string,desc:string,robots:string} for the page being shown. Never empty: falls back to the page's own title and text. */
    public static function for_request(): array {
        $post = is_singular() ? get_queried_object() : null;
        $post = $post instanceof WP_Post ? $post : null;
        $defaults = (array) apply_filters('weam_seo_defaults', [], $post);
        $title = (string) ($defaults['title'] ?? '');
        $desc  = (string) ($defaults['desc'] ?? '');
        if ($post) {                                              // an editor's own words win over every default
            $t = trim((string) get_post_meta($post->ID, self::TITLE, true));
            $d = trim((string) get_post_meta($post->ID, self::DESC, true));
            if ($t !== '') { $title = $t; }
            if ($d !== '') { $desc = $d; }
        }
        if ($title === '' && $post) { $title = $post->post_title . ' | ' . get_bloginfo('name'); }
        if ($desc === '' && $post) { $desc = $post->post_excerpt !== '' ? $post->post_excerpt : wp_trim_words(strip_shortcodes($post->post_content), 30, ''); }
        if ($desc === '') { $desc = (string) get_bloginfo('description'); }
        return ['title' => self::shorten($title, self::MAX_TITLE), 'desc' => self::shorten($desc, self::MAX_DESC), 'robots' => self::robots()];
    }

    /** `noindex,follow` where the page would be thin or empty: today only the case-study list with no approved story. */
    public static function robots(): string {
        if (is_404() || is_search()) { return 'noindex,follow'; }
        if (is_post_type_archive('weam_case_study') && !have_posts()) { return 'noindex,follow'; }
        return '';
    }

    public static function title($title) {
        if (is_404() || is_search()) { return $title; }
        $t = self::for_request()['title'];
        return $t !== '' ? $t : $title;
    }

    public static function head(): void {
        if (is_admin()) { return; }
        $seo = self::for_request();
        if ($seo['robots'] !== '') { printf("<meta name=\"robots\" content=\"%s\">\n", esc_attr($seo['robots'])); }
        printf("<meta name=\"theme-color\" content=\"%s\">\n<meta name=\"color-scheme\" content=\"light\">\n", esc_attr(self::THEME_COLOR));      // on every page, the 404 too: the browser bar and the overscroll take the page colour
        if (is_404() || is_search()) { return; }
        $icon = function_exists('get_theme_file_path') && file_exists(get_theme_file_path('assets/img/favicon.svg')) ? get_theme_file_uri('assets/img/favicon.svg') : '';
        if ($icon !== '') { printf("<link rel=\"icon\" href=\"%s\" type=\"image/svg+xml\">\n", esc_url($icon)); }
        if ($seo['desc'] !== '') { printf("<meta name=\"description\" content=\"%s\">\n", esc_attr($seo['desc'])); }
        $url = self::canonical();
        if ($url !== '') { printf("<link rel=\"canonical\" href=\"%s\">\n", esc_url($url)); }
        $cards = ['og:site_name' => get_bloginfo('name'), 'og:type' => 'website', 'og:locale' => 'en_US', 'og:title' => $seo['title'], 'og:description' => $seo['desc'], 'og:url' => $url,
                  'twitter:card' => 'summary_large_image', 'twitter:title' => $seo['title'], 'twitter:description' => $seo['desc']];
        $image = self::image();
        if ($image !== '') {
            $cards += ['og:image' => $image, 'og:image:type' => 'image/png', 'og:image:width' => '1200', 'og:image:height' => '630', 'og:image:alt' => self::IMAGE_ALT, 'twitter:image' => $image, 'twitter:image:alt' => self::IMAGE_ALT];
        }
        foreach ($cards as $name => $value) {
            if ($value === '') { continue; }
            printf("<meta %s=\"%s\" content=\"%s\">\n", str_starts_with($name, 'og:') ? 'property' : 'name', esc_attr($name), esc_attr((string) $value));
        }
    }

    public static function meta_boxes(): void {
        foreach (self::TYPES as $type) {
            add_meta_box('weam_seo', 'Search title and description', [__CLASS__, 'render'], $type, 'normal', 'low');
        }
    }

    public static function render(WP_Post $post): void {
        wp_nonce_field('weam_seo_save', 'weam_seo_nonce');
        $defaults = (array) apply_filters('weam_seo_defaults', [], $post);
        echo '<p>Shown in search results. Leave empty to use the default (shown as the placeholder). Each page needs its own.</p>';
        printf('<p><label for="%1$s"><strong>Title (up to %2$d characters, ending with | weam|FinanceOS)</strong></label><br><input id="%1$s" name="%1$s" class="widefat" maxlength="%2$d" value="%3$s" placeholder="%4$s"></p>',
            esc_attr(self::TITLE), self::MAX_TITLE, esc_attr((string) get_post_meta($post->ID, self::TITLE, true)), esc_attr((string) ($defaults['title'] ?? '')));
        printf('<p><label for="%1$s"><strong>Description (about 150 characters)</strong></label><br><textarea id="%1$s" name="%1$s" rows="3" class="widefat" maxlength="%2$d" placeholder="%4$s">%3$s</textarea></p>',
            esc_attr(self::DESC), self::MAX_DESC, esc_textarea((string) get_post_meta($post->ID, self::DESC, true)), esc_attr((string) ($defaults['desc'] ?? '')));
    }

    public static function save(int $post_id, WP_Post $post): void {
        if (defined('DOING_AUTOSAVE') && DOING_AUTOSAVE) { return; }
        if (!isset($_POST['weam_seo_nonce']) || !wp_verify_nonce(sanitize_text_field(wp_unslash($_POST['weam_seo_nonce'])), 'weam_seo_save')) { return; }
        if (!current_user_can('edit_post', $post_id)) { return; }
        foreach ([self::TITLE => self::MAX_TITLE, self::DESC => self::MAX_DESC] as $key => $max) {
            if (!isset($_POST[$key])) { continue; }
            $clean = self::shorten(sanitize_text_field(wp_unslash((string) $_POST[$key])), $max);
            if ($clean === '') { delete_post_meta($post_id, $key); } else { update_post_meta($post_id, $key, $clean); }
        }
    }
}
