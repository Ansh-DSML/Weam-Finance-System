<?php
/**
 * FILE: wordpress/wp-content/plugins/weam-core/includes/class-weam-cpt.php
 * DOES: Registers custom post types so marketing content is edited in wp-admin instead of in PHP files, and the edit screens for their fields.
 * HOLDS: weam_integration (per-connector pages under /integrations/<slug>/), weam_module (command cards, product pages under /platform/<slug>/),
 *       weam_faq (private: shown on pages, never its own URL), weam_case_study (/case-studies/). Meta boxes for card KPI, modules, bullet list and
 *       link; each save checks nonce, capability and sanitises. The /platform/ and /integrations/ URLs belong to ordinary pages, so those two types
 *       have no archive (an archive on the same slug would hijack the page). Connector pages also carry the "verified on" date: without a real,
 *       past date the page is not public (verified_on(), integration_facts()). Case studies work the same way: without the date the customer gave
 *       written permission (approved_on()) the story is not listed and its address is a 404, so nothing anonymous or invented can be published by accident.
 */
defined('ABSPATH') || exit;

class Weam_CPT {
    /** type => [label, url slug, dashicon, has_archive, public] */
    private const TYPES = [
        'weam_integration' => ['Integrations', 'integrations', 'admin-plugins', false, true],
        'weam_module'      => ['Command cards', 'platform', 'screenoptions', false, true],
        'weam_faq'         => ['FAQs', 'faq', 'editor-help', false, false],
        'weam_case_study'  => ['Case studies', 'case-studies', 'portfolio', true, true],
    ];
    /** meta key => label for the command-card edit screen */
    public const MODULE_FIELDS = [
        '_weam_kpi'    => ['Headline KPI (example or demo figure, see the claims register)', 'text'],
        '_weam_mods'   => ['Modules covered', 'text'],
        '_weam_points' => ['Capabilities, one per line', 'textarea'],
        '_weam_url'    => ['Product page link (optional, relative like /platform/royalty-engine/)', 'text'],
    ];

    /** meta key => [label, type] for the product page (the deep-dive under /platform/<card>/) */
    public const PRODUCT_FIELDS = [
        '_weam_sandbox'      => ['Live sandbox (type royalty for the royalty sandbox, leave empty for none)', 'text'],
        '_weam_widget'       => ['Ask FinanceOS widget (type assistant to show it here when it is switched on in Settings > Weam, leave empty for none)', 'text'],
        '_weam_before_after' => ['Before and with weam|FinanceOS, one pair per line as: Before | With weam|FinanceOS', 'textarea'],
        '_weam_matrix'       => ['Feature matrix, one per line as: Feature | small, large or both (small = 100 locations or fewer, large = over 100)', 'textarea'],
        '_weam_demo_title'   => ['Demo visual: title', 'text'],
        '_weam_demo'         => ['Demo visual: a table, one row per line, cells separated by |; the first line is the header; a cell like meter:72 shows a 0-100 meter', 'textarea'],
        '_weam_demo_note'    => ['Demo visual: note shown under the table (say that it is demo data)', 'text'],
    ];
    /** meta key => [label, type] for the connector page edit screen */
    public const INTEGRATION_FIELDS = [
        '_weam_verified_on' => ['Verified in production on (YYYY-MM-DD, the day a real sync was observed). Leave empty and the page stays hidden.', 'text'],
        '_weam_syncs'       => ['What it syncs, one item per line (maximum 12)', 'textarea'],
        '_weam_setup_time'  => ['Typical setup time (only a figure you have measured)', 'text'],
        '_weam_faq'         => ['Questions, one per line as: Question | Answer (maximum 8)', 'textarea'],
    ];

    /** meta key => [label, type] for a case study. The first is the gate: no permission date, no public page. */
    public const CASE_FIELDS = [
        '_weam_approved_on' => ['Customer gave written permission to publish this story, its name and its numbers on (YYYY-MM-DD). Leave empty and the story stays hidden.', 'text'],
        '_weam_customer'    => ['Customer name, exactly as they agreed to it', 'text'],
        '_weam_result'      => ['Headline result, with its source (for example: "Recovered 41,000 in unpaid royalties in the first quarter, per the customer\'s ledger")', 'text'],
        '_weam_quote'       => ['Quote, word for word as the customer approved it (optional)', 'textarea'],
        '_weam_quote_by'    => ['Who said it (name and role, optional)', 'text'],
    ];

    public static function init(): void {
        add_action('init', [__CLASS__, 'register']);
        add_action('save_post_weam_case_study', [__CLASS__, 'save_case'], 10, 2);
        add_action('pre_get_posts', [__CLASS__, 'only_approved_stories']);
        add_action('template_redirect', [__CLASS__, 'hide_unapproved_story']);
        add_action('add_meta_boxes', [__CLASS__, 'meta_boxes']);
        add_action('save_post_weam_module', [__CLASS__, 'save_module'], 10, 2);
        add_action('save_post_weam_module', [__CLASS__, 'save_product'], 10, 2);
        add_action('save_post_weam_integration', [__CLASS__, 'save_integration'], 10, 2);
    }

    /** A valid, real date that is not in the future, or null. This is the editorial half of "only live connectors have pages" (the other half is the catalogue). */
    public static function verified_on(int $post_id): ?string {
        $v = (string) get_post_meta($post_id, '_weam_verified_on', true);
        if (!preg_match('/^(\d{4})-(\d{2})-(\d{2})$/', $v, $m) || !checkdate((int) $m[2], (int) $m[3], (int) $m[1])) { return null; }
        return $v <= gmdate('Y-m-d') ? $v : null;
    }

    /** The day the customer gave written permission, if it is a real date that is not in the future; otherwise null (the story stays hidden). */
    public static function approved_on(int $post_id): ?string {
        $v = (string) get_post_meta($post_id, '_weam_approved_on', true);
        if (!preg_match('/^(\d{4})-(\d{2})-(\d{2})$/', $v, $m) || !checkdate((int) $m[2], (int) $m[3], (int) $m[1])) { return null; }
        return $v <= gmdate('Y-m-d') ? $v : null;
    }

    /** The list at /case-studies/ shows only approved stories. */
    public static function only_approved_stories(\WP_Query $q): void {
        if (is_admin() || !$q->is_main_query() || !$q->is_post_type_archive('weam_case_study')) { return; }
        $q->set('meta_query', [['key' => '_weam_approved_on', 'value' => gmdate('Y-m-d'), 'compare' => '<=', 'type' => 'CHAR'], ['key' => '_weam_approved_on', 'value' => '', 'compare' => '!=']]);
    }

    /** A story's own address is a 404 until the permission date is set, even if the post is published. */
    public static function hide_unapproved_story(): void {
        if (!is_singular('weam_case_study')) { return; }
        $post = get_queried_object();
        if ($post instanceof \WP_Post && !self::approved_on($post->ID)) {
            global $wp_query;
            $wp_query->set_404();
            status_header(404);
            nocache_headers();
        }
    }

    /** @return array{verified_on:?string,syncs:string[],setup_time:string,faq:array<int,array{0:string,1:string}>} */
    public static function integration_facts(int $post_id): array {
        $lines = static fn(string $k): array => array_values(array_filter(array_map('trim', preg_split('/\R/', (string) get_post_meta($post_id, $k, true)) ?: [])));
        $faq = [];
        foreach ($lines('_weam_faq') as $line) {
            $parts = array_map('trim', explode('|', $line, 2));
            if (count($parts) === 2 && $parts[0] !== '' && $parts[1] !== '') { $faq[] = [$parts[0], $parts[1]]; }
        }
        return ['verified_on' => self::verified_on($post_id), 'syncs' => $lines('_weam_syncs'), 'setup_time' => trim((string) get_post_meta($post_id, '_weam_setup_time', true)), 'faq' => $faq];
    }

    public static function register(): void {
        foreach (self::TYPES as $key => [$label, $slug, $icon, $archive, $public]) {
            register_post_type($key, [
                'label' => $label, 'public' => $public, 'show_ui' => true, 'show_in_rest' => true,
                'menu_icon' => "dashicons-$icon", 'has_archive' => $archive,
                'rewrite' => $public ? ['slug' => $slug, 'with_front' => false] : false,
                'supports' => ['title', 'editor', 'excerpt', 'thumbnail', 'page-attributes'],
            ]);
        }
    }

    public static function meta_boxes(): void {
        add_meta_box('weam_module_fields', 'Command card fields', [__CLASS__, 'render_module'], 'weam_module', 'normal', 'high');
        add_meta_box('weam_product_fields', 'Product page fields (the summary line is the Excerpt)', [__CLASS__, 'render_product'], 'weam_module', 'normal', 'default');
        add_meta_box('weam_case_fields', 'Case study: permission and facts', [__CLASS__, 'render_case'], 'weam_case_study', 'normal', 'high');
        add_meta_box('weam_integration_fields', 'Connector page fields', [__CLASS__, 'render_integration'], 'weam_integration', 'normal', 'high');
    }

    public static function render_product(\WP_Post $post): void {
        wp_nonce_field('weam_product_save', 'weam_product_nonce');
        foreach (self::PRODUCT_FIELDS as $key => [$label, $type]) {
            $v = (string) get_post_meta($post->ID, $key, true);
            printf('<p><label for="%1$s"><strong>%2$s</strong></label><br>', esc_attr($key), esc_html($label));
            if ($type === 'textarea') {
                printf('<textarea id="%1$s" name="%1$s" rows="7" class="widefat">%2$s</textarea></p>', esc_attr($key), esc_textarea($v));
            } else {
                printf('<input id="%1$s" name="%1$s" value="%2$s" class="widefat"></p>', esc_attr($key), esc_attr($v));
            }
        }
    }

    public static function save_product(int $post_id, \WP_Post $post): void {
        if (defined('DOING_AUTOSAVE') && DOING_AUTOSAVE) { return; }
        if (!isset($_POST['weam_product_nonce']) || !wp_verify_nonce(sanitize_text_field(wp_unslash($_POST['weam_product_nonce'])), 'weam_product_save')) { return; }
        if (!current_user_can('edit_post', $post_id)) { return; }
        foreach (self::PRODUCT_FIELDS as $key => [, $type]) {
            if (!isset($_POST[$key])) { continue; }
            $raw = (string) wp_unslash($_POST[$key]);
            $clean = $type === 'textarea' ? sanitize_textarea_field($raw) : sanitize_text_field($raw);
            if ($key === '_weam_sandbox' && $clean !== 'royalty') { $clean = ''; }
            if ($key === '_weam_widget' && $clean !== 'assistant') { $clean = ''; }
            update_post_meta($post_id, $key, $clean);
        }
    }

    public static function render_case(\WP_Post $post): void {
        wp_nonce_field('weam_case_save', 'weam_case_nonce');
        echo '<p>Only real customers, only with their written permission, only numbers they can confirm. The story is public once the permission date below is set.</p>';
        foreach (self::CASE_FIELDS as $key => [$label, $type]) {
            $v = (string) get_post_meta($post->ID, $key, true);
            printf('<p><label for="%1$s"><strong>%2$s</strong></label><br>', esc_attr($key), esc_html($label));
            if ($type === 'textarea') { printf('<textarea id="%1$s" name="%1$s" rows="3" class="widefat">%2$s</textarea></p>', esc_attr($key), esc_textarea($v)); }
            else { printf('<input id="%1$s" name="%1$s" value="%2$s" class="widefat"></p>', esc_attr($key), esc_attr($v)); }
        }
    }

    public static function save_case(int $post_id, \WP_Post $post): void {
        if (defined('DOING_AUTOSAVE') && DOING_AUTOSAVE) { return; }
        if (!isset($_POST['weam_case_nonce']) || !wp_verify_nonce(sanitize_text_field(wp_unslash($_POST['weam_case_nonce'])), 'weam_case_save')) { return; }
        if (!current_user_can('edit_post', $post_id)) { return; }
        foreach (self::CASE_FIELDS as $key => [, $type]) {
            if (!isset($_POST[$key])) { continue; }
            $clean = $type === 'textarea' ? sanitize_textarea_field(wp_unslash((string) $_POST[$key])) : sanitize_text_field(wp_unslash((string) $_POST[$key]));
            if ($key === '_weam_approved_on' && $clean !== '' && !preg_match('/^\d{4}-\d{2}-\d{2}$/', $clean)) { $clean = ''; }
            update_post_meta($post_id, $key, $clean);
        }
    }

    public static function render_integration(\WP_Post $post): void {
        wp_nonce_field('weam_integration_save', 'weam_integration_nonce');
        echo '<p>This page is public only when the connector is <code>live</code> and <code>verified</code> in <code>services/integrations/data/integrations.json</code> <em>and</em> the date below is set.</p>';
        foreach (self::INTEGRATION_FIELDS as $key => [$label, $type]) {
            $v = (string) get_post_meta($post->ID, $key, true);
            printf('<p><label for="%1$s"><strong>%2$s</strong></label><br>', esc_attr($key), esc_html($label));
            if ($type === 'textarea') {
                printf('<textarea id="%1$s" name="%1$s" rows="6" class="widefat">%2$s</textarea></p>', esc_attr($key), esc_textarea($v));
            } else {
                printf('<input id="%1$s" name="%1$s" value="%2$s" class="widefat"></p>', esc_attr($key), esc_attr($v));
            }
        }
    }

    public static function save_integration(int $post_id, \WP_Post $post): void {
        if (defined('DOING_AUTOSAVE') && DOING_AUTOSAVE) { return; }
        if (!isset($_POST['weam_integration_nonce']) || !wp_verify_nonce(sanitize_text_field(wp_unslash($_POST['weam_integration_nonce'])), 'weam_integration_save')) { return; }
        if (!current_user_can('edit_post', $post_id)) { return; }
        $limits = ['_weam_syncs' => 12, '_weam_faq' => 8];
        foreach (self::INTEGRATION_FIELDS as $key => [, $type]) {
            if (!isset($_POST[$key])) { continue; }
            $raw = (string) wp_unslash($_POST[$key]);
            if ($type === 'textarea') {
                $lines = array_slice(array_values(array_filter(array_map('sanitize_text_field', preg_split('/\R/', $raw) ?: []))), 0, $limits[$key]);
                $clean = implode("\n", $lines);
            } else {
                $clean = sanitize_text_field($raw);
                if ($key === '_weam_verified_on' && $clean !== '' && !preg_match('/^\d{4}-\d{2}-\d{2}$/', $clean)) { $clean = ''; }
            }
            update_post_meta($post_id, $key, $clean);
        }
    }

    public static function render_module(\WP_Post $post): void {
        wp_nonce_field('weam_module_save', 'weam_module_nonce');
        foreach (self::MODULE_FIELDS as $key => [$label, $type]) {
            $v = (string) get_post_meta($post->ID, $key, true);
            printf('<p><label for="%1$s"><strong>%2$s</strong></label><br>', esc_attr($key), esc_html($label));
            if ($type === 'textarea') {
                printf('<textarea id="%1$s" name="%1$s" rows="6" class="widefat">%2$s</textarea></p>', esc_attr($key), esc_textarea($v));
            } else {
                printf('<input id="%1$s" name="%1$s" value="%2$s" class="widefat"></p>', esc_attr($key), esc_attr($v));
            }
        }
    }

    public static function save_module(int $post_id, \WP_Post $post): void {
        if (defined('DOING_AUTOSAVE') && DOING_AUTOSAVE) { return; }
        if (!isset($_POST['weam_module_nonce']) || !wp_verify_nonce(sanitize_text_field(wp_unslash($_POST['weam_module_nonce'])), 'weam_module_save')) { return; }
        if (!current_user_can('edit_post', $post_id)) { return; }
        foreach (self::MODULE_FIELDS as $key => [, $type]) {
            if (!isset($_POST[$key])) { continue; }
            $raw = wp_unslash($_POST[$key]);
            $clean = $type === 'textarea' ? sanitize_textarea_field($raw) : ($key === '_weam_url' ? esc_url_raw($raw) : sanitize_text_field($raw));
            update_post_meta($post_id, $key, $clean);
        }
    }
}
