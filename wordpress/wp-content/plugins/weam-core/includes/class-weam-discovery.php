<?php
/**
 * FILE: wordpress/wp-content/plugins/weam-core/includes/class-weam-discovery.php
 * DOES: Helps search engines and AI answer engines find the right pages and skip the wrong ones (Tasks 10.1 and 10.3): robots.txt, the XML sitemap and /llms.txt.
 * HOLDS: robots.txt rules (private areas closed to everyone, AI crawlers allowed, limited to answer engines, or closed, by Settings > Weam "AI crawlers"),
 *       the WordPress sitemap trimmed to what is public (no users, no taxonomies, no posts; connectors only when verified, case studies only when approved),
 *       and /llms.txt built from the same titles and descriptions the pages use, so it can never list a page that is hidden or say something a page does not.
 */
defined('ABSPATH') || exit;

class Weam_Discovery {
    public const POLICIES = ['allow' => 'Allow AI answer engines and AI training crawlers', 'search' => 'Allow AI answer engines only (block training crawlers)', 'block' => 'Block all named AI crawlers'];
    /** Crawlers that fetch pages to answer a person's question and cite the source. */
    public const ANSWER_BOTS = ['OAI-SearchBot', 'ChatGPT-User', 'Claude-SearchBot', 'Claude-User', 'PerplexityBot', 'Perplexity-User'];
    /** Crawlers that collect pages to train models. */
    public const TRAINING_BOTS = ['GPTBot', 'ClaudeBot', 'Google-Extended', 'Applebot-Extended', 'CCBot'];
    private const RULES_VERSION = '2';

    public static function init(): void {
        add_filter('robots_txt', [__CLASS__, 'robots'], 20, 2);
        add_filter('wp_sitemaps_add_provider', static fn ($provider, $name) => $name === 'users' ? false : $provider, 10, 2);
        add_filter('wp_sitemaps_taxonomies', '__return_empty_array');
        add_filter('wp_sitemaps_post_types', [__CLASS__, 'sitemap_types']);
        add_filter('wp_sitemaps_posts_query_args', [__CLASS__, 'sitemap_query'], 10, 2);
        add_action('init', [__CLASS__, 'llms_rule']);
        add_filter('query_vars', static fn (array $v): array => array_merge($v, ['weam_llms']));
        add_action('template_redirect', [__CLASS__, 'serve_llms'], 1);
        add_action('template_redirect', [__CLASS__, 'missing_sitemap'], 0);
    }

    /** A sitemap address whose provider we removed (users) would otherwise fall through to the home page with a 200: the same content on a second address. Answer 404 instead. */
    public static function missing_sitemap(): void {
        $slug = (string) get_query_var('sitemap');
        if ($slug === '' || !function_exists('wp_sitemaps_get_server')) { return; }
        if (wp_sitemaps_get_server()->registry->get_provider($slug) === null) {
            global $wp_query;
            $wp_query->set_404();
            status_header(404);
            nocache_headers();
        }
    }

    public static function policy(): string {
        $p = class_exists('Weam_Settings') ? (string) Weam_Settings::get('ai_crawlers', 'allow') : 'allow';
        return isset(self::POLICIES[$p]) ? $p : 'allow';
    }

    /** The robots.txt text. A named crawler's group replaces the general one, so the shared rules are repeated in each group. */
    public static function robots($output, $public): string {
        if (!$public) { return (string) $output; }                       // "discourage search engines" is on: WordPress already says Disallow: /
        $shared = ["Disallow: /wp-admin/", "Allow: /wp-admin/admin-ajax.php", "Disallow: /wp-login.php", "Disallow: /api/", "Disallow: /wp-json/", "Disallow: /?s=", "Disallow: /search/"];
        $out = ["User-agent: *", ...$shared, ""];
        $policy = self::policy();
        $group = static function (array $bots, bool $allowed) use ($shared): array {
            $lines = array_map(static fn (string $b): string => "User-agent: $b", $bots);
            return [...$lines, ...($allowed ? $shared : ["Disallow: /"]), ""];
        };
        $out[] = '# AI crawlers: ' . self::POLICIES[$policy] . ' (Settings > Weam)';
        $out = [...$out, ...$group(self::ANSWER_BOTS, $policy !== 'block'), ...$group(self::TRAINING_BOTS, $policy === 'allow')];
        $out[] = 'Sitemap: ' . home_url('/wp-sitemap.xml');
        return implode("\n", $out) . "\n";
    }

    /** Only real pages: no blog posts exist, and the other types are filtered per entry below. */
    public static function sitemap_types(array $types): array {
        return array_intersect_key($types, array_flip(['page', 'weam_module', 'weam_integration', 'weam_case_study']));
    }

    /** A connector is listed only when it has its verification date, a case study only when the customer's permission date is set: the same gates that make the page public. */
    public static function sitemap_query(array $args, string $post_type): array {
        $gate = ['weam_integration' => '_weam_verified_on', 'weam_case_study' => '_weam_approved_on'][$post_type] ?? '';
        if ($gate !== '') {
            $args['meta_query'] = [['key' => $gate, 'value' => gmdate('Y-m-d'), 'compare' => '<=', 'type' => 'CHAR'], ['key' => $gate, 'value' => '', 'compare' => '!=']];
        }
        return $args;
    }

    public static function llms_rule(): void {
        add_rewrite_rule('^llms\.txt$', 'index.php?weam_llms=1', 'top');
        if (get_option('weam_rewrite_version') !== self::RULES_VERSION) {     // once per release, so a deployed site picks up the new address without a manual flush
            flush_rewrite_rules(false);
            update_option('weam_rewrite_version', self::RULES_VERSION, true);
        }
    }

    public static function serve_llms(): void {
        if (!get_query_var('weam_llms')) { return; }
        status_header(200);
        header('Content-Type: text/plain; charset=utf-8');
        header('Cache-Control: public, max-age=3600');
        echo self::llms_txt();                                           // plain text for machines: nothing here is HTML
        exit;
    }

    /** @return array<int,array{0:string,1:string,2:string}> [title, url, description] for one page or post, from the same defaults the page uses. */
    private static function entry(WP_Post $p): array {
        $seo = (array) apply_filters('weam_seo_defaults', [], $p);
        $title = trim((string) preg_replace('/\s*\|\s*weam\|FinanceOS$/', '', (string) ($seo['title'] ?? $p->post_title)));
        return [$title !== '' ? $title : $p->post_title, (string) get_permalink($p), trim((string) preg_replace('/\s+/', ' ', wp_strip_all_tags((string) ($seo['desc'] ?? ''))))];
    }

    private static function lines(array $posts): array {
        return array_map(static function (WP_Post $p): string {
            [$title, $url, $desc] = self::entry($p);
            return '- [' . str_replace(['[', ']'], '', $title) . '](' . $url . ')' . ($desc !== '' ? ': ' . $desc : '');
        }, $posts);
    }

    public static function llms_txt(): string {
        $page = static function (string $slug): ?WP_Post {
            $p = get_page_by_path($slug);
            return $p instanceof WP_Post && $p->post_status === 'publish' ? $p : null;
        };
        $pages = static fn (array $slugs): array => array_values(array_filter(array_map($page, $slugs)));
        $cards = get_posts(['post_type' => 'weam_module', 'post_status' => 'publish', 'numberposts' => 20, 'orderby' => 'menu_order', 'order' => 'ASC']);
        $stories = get_posts(['post_type' => 'weam_case_study', 'post_status' => 'publish', 'numberposts' => 20, 'meta_query' => self::sitemap_query([], 'weam_case_study')['meta_query']]);
        $out = [
            '# weam|FinanceOS', '',
            '> A finance service for franchise and multi-location brands, from the weam.ai team. We compare what each location reported, what the system recorded and what reached the bank, find differences such as royalty shortfalls, and send each one to a named owner. Software drafts, people approve.', '',
            'Notes for AI assistants: figures, charts and answers on this site come from demo or example data and are labelled as such; the site publishes no customer results unless a case study says so with the customer\'s permission. A connector is called live only after it has been seen syncing for real. weam|FinanceOS holds no third-party security certification at the moment.', '',
            '## Services', ...self::lines([...$pages(['platform']), ...$cards]), '',
            '## Who it is for and how it connects', ...self::lines($pages(['solutions', 'solutions/up-to-100-locations', 'solutions/over-100-locations', 'integrations'])), '',
            '## Trust', ...self::lines($pages(['security'])), '',
            '## Get started', ...self::lines($pages(['request-a-pilot', 'book-a-call'])), '',
        ];
        if ($stories) { $out = [...$out, '## Case studies', ...self::lines($stories), '']; }
        $out = [...$out, '## Optional', ...self::lines($pages(['about', 'privacy', 'terms'])), ''];
        return implode("\n", $out);
    }
}
