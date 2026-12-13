<?php
/**
 * FILE: wordpress/wp-content/plugins/weam-core/includes/class-weam-schema.php
 * DOES: Prints structured data (JSON-LD) in the page head for search engines and AI answer engines.
 * HOLDS: Organization on every page (with a contact point only when a contact email is set) and WebSite on the home page; BreadcrumbList on inner pages, product pages, case studies and
 *       connector pages; SoftwareApplication on /platform/, on each product page and on a public connector page. Nothing is marked up that the page does not show: no price, no star score, no customer quote.
 *       emit() is the one place that encodes, with < > & escaped so a stray "</script>" in an editor's text can never break out of the tag. breadcrumbs() is shared by every page type with a trail.
 */
defined('ABSPATH') || exit;

class Weam_Schema {
    public static function init(): void {
        add_action('wp_head', [__CLASS__, 'org']);
        add_action('wp_head', [__CLASS__, 'integration']);
        add_action('wp_head', [__CLASS__, 'module']);
        add_action('wp_head', [__CLASS__, 'pages']);
    }

    /** Provider block reused by the software markup. */
    private static function provider(): array {
        return ['@type' => 'Organization', 'name' => 'Weam', 'url' => home_url('/')];
    }

    /** Home: WebSite. Inner pages and case studies: a trail from Home. /platform/: the product itself. */
    public static function pages(): void {
        if (is_front_page()) {
            self::emit(['@context' => 'https://schema.org', '@type' => 'WebSite', 'name' => 'weam|FinanceOS', 'url' => home_url('/'), 'description' => 'A finance service for franchise and multi-location brands.']);
            return;
        }
        if (is_post_type_archive('weam_case_study')) {
            self::emit(self::breadcrumbs([['Home', home_url('/')], ['Case studies', '']]));
            return;
        }
        $post = is_singular() ? get_queried_object() : null;
        if (!$post instanceof \WP_Post) { return; }
        if ($post->post_type === 'weam_case_study') {
            self::emit(self::breadcrumbs([['Home', home_url('/')], ['Case studies', (string) get_post_type_archive_link('weam_case_study')], [get_the_title($post), '']]));
        } elseif ($post->post_type === 'page') {
            $trail = [['Home', home_url('/')]];
            if ($post->post_parent) { $trail[] = [get_the_title($post->post_parent), (string) get_permalink($post->post_parent)]; }     // a plan page sits under Solutions
            self::emit(self::breadcrumbs([...$trail, [get_the_title($post), '']]));
            if ($post->post_name === 'platform') {
                $offers = array_values(array_map(static fn ($c): array => ['@type' => 'Offer', 'itemOffered' => ['@type' => 'Service', 'name' => get_the_title($c)]],
                                                 get_posts(['post_type' => 'weam_module', 'post_status' => 'publish', 'numberposts' => 20, 'orderby' => 'menu_order', 'order' => 'ASC'])));
                self::emit(['@context' => 'https://schema.org', '@type' => 'Service', 'name' => 'weam|FinanceOS', 'url' => get_permalink($post), 'serviceType' => 'Finance intelligence for franchise and multi-location brands',
                            'description' => 'A finance service for franchise and multi-location brands.', 'provider' => self::provider(),
                            'hasOfferCatalog' => ['@type' => 'OfferCatalog', 'name' => 'Services', 'itemListElement' => $offers]]);
            }
        }
    }

    /** @param array<string,mixed> $data */
    public static function emit(array $data): void {
        echo '<script type="application/ld+json">' . wp_json_encode($data, JSON_UNESCAPED_SLASHES | JSON_HEX_TAG | JSON_HEX_AMP) . '</script>' . "\n";
    }

    /** @param array<int,array{0:string,1:string}> $trail [[name, url], ...] from the home page to the current page (the last url may be empty) */
    public static function breadcrumbs(array $trail): array {
        $items = [];
        foreach (array_values($trail) as $i => [$name, $url]) {
            $items[] = ['@type' => 'ListItem', 'position' => $i + 1, 'name' => $name] + ($url !== '' ? ['item' => $url] : []);
        }
        return ['@context' => 'https://schema.org', '@type' => 'BreadcrumbList', 'itemListElement' => $items];
    }

    /** The product page trail: Home > Platform > this card. */
    public static function module(): void {
        if (!is_singular('weam_module')) { return; }
        $post = get_queried_object();
        if (!$post instanceof \WP_Post) { return; }
        self::emit(self::breadcrumbs([['Home', home_url('/')], ['Services', home_url('/platform/')], [get_the_title($post), '']]));
        $defaults = (array) apply_filters('weam_seo_defaults', [], $post);
        $summary = trim(wp_strip_all_tags((string) ($defaults['desc'] ?? '')));
        $app = ['@context' => 'https://schema.org', '@type' => 'Service', 'name' => get_the_title($post), 'url' => get_permalink($post),
                'serviceType' => 'Finance intelligence for franchise and multi-location brands', 'provider' => self::provider()];
        if ($summary !== '') { $app['description'] = $summary; }
        self::emit($app);
    }

    public static function integration(): void {
        if (!is_singular('weam_integration') || !class_exists('Weam_CPT')) { return; }
        $post = get_queried_object();
        if (!$post instanceof \WP_Post || !Weam_CPT::verified_on($post->ID)) { return; }
        $facts = Weam_CPT::integration_facts($post->ID);
        $name  = get_the_title($post);
        $app   = [
            '@context' => 'https://schema.org', '@type' => 'Service',
            'name' => 'weam|FinanceOS connector for ' . $name, 'url' => get_permalink($post),
            'serviceType' => 'Integration',
            'provider' => ['@type' => 'Organization', 'name' => 'Weam', 'url' => home_url('/')],
        ];
        $summary = trim(wp_strip_all_tags(get_the_excerpt($post)));
        if ($summary !== '') { $app['description'] = $summary; }
        if ($facts['syncs']) { $app['description'] = trim(($app['description'] ?? '') . ' Syncs: ' . implode(', ', $facts['syncs']) . '.'); }
        self::emit($app);
        self::emit(self::breadcrumbs([['Home', home_url('/')], ['Integrations', home_url('/integrations/')], [$name, '']]));
    }

    public static function org(): void {
        $data = [
            '@context' => 'https://schema.org', '@type' => 'Organization',
            'name' => 'Weam', 'url' => home_url('/'),
            'description' => 'A finance service for franchise and multi-location brands.',
        ];
        $email = class_exists('Weam_Settings') ? sanitize_email((string) Weam_Settings::get('contact_email')) : '';
        if (is_email($email)) { $data['contactPoint'] = ['@type' => 'ContactPoint', 'email' => $email, 'contactType' => 'sales']; }
        self::emit($data);
    }
}
