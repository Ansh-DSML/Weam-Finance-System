<?php
/**
 * FILE: wordpress/wp-content/themes/weam/inc/enqueue.php
 * DOES: Registers and loads theme stylesheets, scripts and fonts, and passes runtime config
 *       (API base, logo base and the list of logo files that exist) to JavaScript.
 * HOLDS: the liquid glass stylesheet and script (every page: the header is on every page), removal of WordPress's emoji detection (an inline script and a stylesheet on every page that the site does not use, and one the CSP would have to allow), CSS in order (tokens.css carries the self-hosted fonts; style-guide.css only on the draft style-guide template), a preload of the Source Serif file that paints the
 *       hero title, per-page JS, and the page config as a JSON data block (#weam-config, read by config.js into window.WEAM). Also drops WordPress's own inline styles and speculation rules, which the Content-Security-Policy would block.
 */
defined('ABSPATH') || exit;

/** The site uses no emoji: WordPress's detection script (inline, writes to sessionStorage) and its stylesheet are dropped from every page. */
add_action('init', static function (): void {
    remove_action('wp_head', 'print_emoji_detection_script', 7);
    remove_action('admin_print_scripts', 'print_emoji_detection_script');
    remove_action('wp_print_styles', 'print_emoji_styles');
    remove_action('admin_print_styles', 'print_emoji_styles');
    remove_filter('the_content_feed', 'wp_staticize_emoji');
    remove_filter('comment_text_rss', 'wp_staticize_emoji');
    remove_filter('wp_mail', 'wp_staticize_emoji_for_email');
});

/** Cache-busting version for a theme asset: its modification time. Assets are served with a 30-day immutable cache, so a changed file MUST change its URL. */
function weam_asset_ver(string $rel): string {
    $path = get_template_directory() . '/assets/' . ltrim($rel, '/');
    return file_exists($path) ? (string) filemtime($path) : (string) wp_get_theme()->get('Version');
}

add_action('wp_enqueue_scripts', function () {
    $uri = get_template_directory_uri() . '/assets';

    wp_enqueue_script('weam-config', "$uri/js/config.js", [], weam_asset_ver('js/config.js'), true);      // reads #weam-config: first, so window.WEAM exists for every other script
    wp_enqueue_script('weam-motion', "$uri/js/motion.js", ['weam-config'], weam_asset_ver('js/motion.js'), true);   // reveal on scroll, count-up, back-to-top button, FAQ filter: every page, all optional enhancements
    wp_enqueue_script('weam-physics', "$uri/js/physics.js", [], weam_asset_ver('js/physics.js'), true);              // springs and momentum: magnetic buttons, throwable hero logos, tilt, scroll lean. Pointer and motion permitting; every page

    wp_enqueue_style('weam-tokens', "$uri/css/tokens.css", [], weam_asset_ver('css/tokens.css'));   // holds the self-hosted @font-face rules
    wp_enqueue_style('weam-base', "$uri/css/base.css", ['weam-tokens'], weam_asset_ver('css/base.css'));
    wp_enqueue_style('weam-sections', "$uri/css/sections.css", ['weam-base'], weam_asset_ver('css/sections.css'));
    if (is_page_template('page-templates/template-style-guide.php')) {   // draft review page: needs the statement card styles from hero.css
        wp_enqueue_style('weam-hero', "$uri/css/hero.css", ['weam-base'], weam_asset_ver('css/hero.css'));
        wp_enqueue_style('weam-style-guide', "$uri/css/style-guide.css", ['weam-base'], weam_asset_ver('css/style-guide.css'));
    }
    if (is_front_page()) {
        wp_enqueue_style('weam-hero', "$uri/css/hero.css", ['weam-base'], weam_asset_ver('css/hero.css'));
        wp_enqueue_script('weam-hero', "$uri/js/hero.js", ['weam-config'], weam_asset_ver('js/hero.js'), true);
        wp_enqueue_script('weam-journey', "$uri/js/journey.js", [], weam_asset_ver('js/journey.js'), true);      // the pilot journey: a marker travels the four stops once when first seen
        wp_enqueue_script('weam-calculator', "$uri/js/calculator.js", ['weam-config'], weam_asset_ver('js/calculator.js'), true);
    }
    if (is_front_page() || is_page_template('page-templates/template-platform.php')) {
        wp_enqueue_script('weam-deck', "$uri/js/deck.js", [], weam_asset_ver('js/deck.js'), true);      // the services deck: one card in front, the rest behind, changing as the visitor scrolls
    }
    if (is_front_page() || is_page_template('page-templates/template-solutions.php')) {
        wp_enqueue_script('weam-tiers', "$uri/js/tiers.js", ['weam-config'], weam_asset_ver('js/tiers.js'), true);   // the two path cards mark the one that matches the calculator's location count
    }
    if (is_singular('weam_module')) {
        $pp = weam_product_page(get_queried_object());          // the same effective values the template uses, so a card whose field was never saved still gets its script
        wp_enqueue_script('weam-product', "$uri/js/product.js", ['weam-config'], weam_asset_ver('js/product.js'), true);
        if ($pp['sandbox'] === 'royalty') {
            wp_enqueue_script('weam-sandbox', "$uri/js/sandbox.js", ['weam-config'], weam_asset_ver('js/sandbox.js'), true);
        }
        if ($pp['widget'] === 'assistant' && weam_assistant_on()) {
            wp_enqueue_script('weam-assistant', "$uri/js/assistant.js", ['weam-config'], weam_asset_ver('js/assistant.js'), true);
        }
    }
    wp_enqueue_script('weam-consent', "$uri/js/consent.js", ['weam-config'], weam_asset_ver('js/consent.js'), true);     // first: every script that counts or stores anything asks it
    wp_enqueue_script('weam-tracking', "$uri/js/tracking.js", ['weam-consent'], weam_asset_ver('js/tracking.js'), true);
    wp_enqueue_script('weam-analytics', "$uri/js/analytics.js", ['weam-consent', 'weam-tracking'], weam_asset_ver('js/analytics.js'), true);
    wp_enqueue_script('weam-forms', "$uri/js/forms.js", ['weam-tracking'], weam_asset_ver('js/forms.js'), true);
    wp_enqueue_script('weam-integrations', "$uri/js/integrations.js", ['weam-config'], weam_asset_ver('js/integrations.js'), true);
    wp_enqueue_style('weam-glass', "$uri/css/glass.css", ['weam-base', 'weam-sections'], weam_asset_ver('css/glass.css'));     // the glass header, pill buttons and the home boxes: after hero.css so it wins any tie, on every page (the header is on every page)
    if (is_front_page()) {                                                                                                                         // the home page in the footer's colours: after glass.css so it wins every tie, and on no other page
        wp_enqueue_style('weam-home', "$uri/css/home.css", ['weam-glass', 'weam-hero'], weam_asset_ver('css/home.css'));
        wp_enqueue_script('weam-home', "$uri/js/home.js", ['weam-motion'], weam_asset_ver('js/home.js'), true);      // the scroll ring on the back-to-top button, the footer picture lighting as it arrives, the marquee's speed, loops that stop when off screen
    }
    wp_enqueue_script('weam-glass', "$uri/js/glass.js", [], weam_asset_ver('js/glass.js'), true);                             // the header state, the nav blob and the pointer highlight on glass: every page, all optional
    if (is_page_template('page-templates/template-audience.php')) {       // the animated scenes of the two plan pages: after glass.css so they win any tie
        $slug = (string) get_post_field('post_name', get_queried_object_id());
        wp_enqueue_style('weam-plans', "$uri/css/plans.css", ['weam-glass'], weam_asset_ver('css/plans.css'));
        wp_enqueue_style('weam-stage', "$uri/css/stage.css", ['weam-plans'], weam_asset_ver('css/stage.css'));                 // the animated picture beside the headline
        wp_enqueue_script('weam-stage', "$uri/js/stage.js", [], weam_asset_ver('js/stage.js'), true);                          // replays its story while it is on screen
        if ($slug === 'up-to-100-locations') {
            wp_enqueue_script('weam-plan-small', "$uri/js/plan-small.js", [], weam_asset_ver('js/plan-small.js'), true);   // problem lines, receipt, ring of tools, outcome board
        } elseif ($slug === 'over-100-locations') {
            wp_enqueue_script('weam-plan-large', "$uri/js/plan-large.js", [], weam_asset_ver('js/plan-large.js'), true);   // problem lines, review-load chart, ranked list, dial
        }
    }
});

/**
 * The version in every font address: ../fonts/<file>.woff2?v=N in tokens.css and home.css, and the same N in the preload below. Fonts are cached for 30 days as immutable, so
 * replacing a font file (or recovering from a browser that kept an old error for its address) means raising N in all three places; a test keeps them equal. The preload
 * address must match the @font-face address exactly, or the browser downloads the font twice.
 */
const WEAM_FONT_VER = '1';

/** Preload the two fonts that paint above the fold: Schibsted Grotesk (the hero title, the LCP) and Tinos (the wordmark) so it never waits for the stylesheet to be parsed. */
add_action('wp_head', function () {
    foreach (['schibsted-grotesk-wght.woff2', 'tinos-400.woff2'] as $font) {          // the hero text and the header wordmark both paint above the fold
        printf(
            '<link rel="preload" href="%s" as="font" type="font/woff2" crossorigin>' . "\n",
            esc_url(get_template_directory_uri() . '/assets/fonts/' . $font . '?v=' . WEAM_FONT_VER)
        );
    }
}, 1);

add_action('after_setup_theme', function () {
    add_theme_support('title-tag');
    add_theme_support('post-thumbnails');
    add_theme_support('html5', ['search-form', 'gallery', 'caption', 'script', 'style']);
    register_nav_menus(['primary' => 'Primary menu', 'footer' => 'Footer menu']);
});

/** The page config as a JSON data block: a type the browser does not run, so it needs no CSP exception; < > & ' " are escaped so editor text can never close the tag. */
add_action('wp_footer', static function (): void {
    $uri = get_template_directory_uri() . '/assets';
    $cfg = [
        'apiBase'  => apply_filters('weam_api_base', '/api/v1'),
        'logoBase' => "$uri/logos",
        'logos'    => (object) weam_logo_map('tools'),     // slug => file name, so the wall only requests files that exist
        'gaId'     => class_exists('Weam_Settings') ? (string) Weam_Settings::get('ga_measurement_id') : '',   // empty = the site's own anonymous counts only
    ];
    printf("<script type=\"application/json\" id=\"weam-config\">%s</script>\n", wp_json_encode($cfg, JSON_HEX_TAG | JSON_HEX_AMP | JSON_HEX_APOS | JSON_HEX_QUOT));
}, 1);

/**
 * The theme draws everything with its own CSS, so WordPress's block, global and classic-theme styles (four inline style blocks on every page), the image
 * auto-size rule and the speculation-rules script are not needed, and the Content-Security-Policy would block them anyway.
 */
add_action('wp_enqueue_scripts', static function (): void {
    foreach (['wp-block-library', 'wp-block-library-theme', 'classic-theme-styles', 'global-styles'] as $h) {
        wp_dequeue_style($h);
        wp_deregister_style($h);
    }
}, 100);
add_action('init', static function (): void {
    remove_action('wp_enqueue_scripts', 'wp_enqueue_global_styles');
    remove_action('wp_footer', 'wp_enqueue_global_styles', 1);
    remove_action('wp_enqueue_scripts', 'wp_enqueue_classic_theme_styles');
    remove_action('wp_head', 'wp_print_auto_sizes_contain_css_fix', 1);
    remove_action('wp_footer', 'wp_print_speculation_rules');
    remove_action('wp_head', 'wp_print_speculation_rules');
});
add_filter('wp_speculation_rules_configuration', '__return_null');
