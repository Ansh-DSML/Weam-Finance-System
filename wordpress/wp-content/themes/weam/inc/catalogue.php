<?php
/**
 * FILE: wordpress/wp-content/themes/weam/inc/catalogue.php
 * DOES: Gives templates the connector catalogue from the integrations service (through the gateway, which caches it) without making a page depend on that service being up.
 * HOLDS: weam_catalogue() (fetched at most every 5 minutes; if the service is down the last good copy is used, and a failure is remembered for 30 s so a dead service is not hit by
 *       every request), weam_catalogue_line() (the honest one-line count), weam_integration_page_url() (a link only for a connector that is live and has a verified, published page),
 *       and the rule that a connector page is 404 unless it is verified in WordPress and not contradicted by the catalogue.
 */
defined('ABSPATH') || exit;

const WEAM_CATALOGUE_TTL = 300;
const WEAM_CATALOGUE_BACKOFF = 30;

function weam_catalogue_valid($d): bool {
    return is_array($d) && isset($d['items'], $d['categories'], $d['counts']) && is_array($d['items']) && is_array($d['categories']) && is_array($d['counts'])
        && isset($d['counts']['live'], $d['counts']['beta'], $d['counts']['on_request'], $d['counts']['total']);
}

/** @return array<string,mixed>|null */
function weam_catalogue(): ?array {
    static $memo = false;
    if ($memo !== false) { return $memo; }
    $fresh = get_transient('weam_catalogue');
    if (weam_catalogue_valid($fresh)) { return $memo = $fresh; }
    $stale = get_option('weam_catalogue_stale');
    if (get_transient('weam_catalogue_down')) { return $memo = (weam_catalogue_valid($stale) ? $stale : null); }
    $base = class_exists('Weam_Settings') ? (string) Weam_Settings::get('gateway_url', 'http://gateway') : 'http://gateway';
    $res  = wp_remote_get(rtrim($base, '/') . '/api/v1/integrations/catalogue', ['timeout' => 2, 'redirection' => 0, 'headers' => ['Accept' => 'application/json']]);
    $data = !is_wp_error($res) && wp_remote_retrieve_response_code($res) === 200 ? json_decode((string) wp_remote_retrieve_body($res), true) : null;
    if (weam_catalogue_valid($data)) {
        set_transient('weam_catalogue', $data, WEAM_CATALOGUE_TTL);
        update_option('weam_catalogue_stale', $data, false);
        return $memo = $data;
    }
    set_transient('weam_catalogue_down', 1, WEAM_CATALOGUE_BACKOFF);
    return $memo = (weam_catalogue_valid($stale) ? $stale : null);
}

/** One sentence that says what is true: how many are live, how many in beta, how many on request. */
function weam_catalogue_line(array $counts): string {
    $live = (int) $counts['live'];
    $beta = (int) $counts['beta'];
    $req  = (int) $counts['on_request'];
    $ask  = 'Tell us your stack and we confirm scope and timing on the call.';
    if ($live === 0 && $beta === 0) {
        return sprintf('No connectors are live yet. %d are on request. %s', $req, $ask);
    }
    $parts = [sprintf('%d %s live', $live, $live === 1 ? 'connector' : 'connectors')];
    if ($beta > 0) { $parts[] = sprintf('%d in beta', $beta); }
    $parts[] = sprintf('%d on request', $req);
    return implode(', ', $parts) . '. ' . $ask;
}

/** The connector's own page, only when the catalogue says it is live and WordPress holds a published page with a verified date. */
function weam_integration_page_url(array $item): ?string {
    if (($item['status'] ?? '') !== 'live') { return null; }
    $post = get_page_by_path(sanitize_title((string) ($item['slug'] ?? '')), OBJECT, 'weam_integration');
    if (!$post instanceof WP_Post || $post->post_status !== 'publish' || !Weam_CPT::verified_on($post->ID)) { return null; }
    return get_permalink($post) ?: null;
}

/** A connector page must be verified in WordPress, and, whenever the catalogue can be read, the catalogue must agree that this connector is live. */
function weam_integration_page_is_public(WP_Post $post): bool {
    if (!class_exists('Weam_CPT') || !Weam_CPT::verified_on($post->ID)) { return false; }
    $cat = weam_catalogue();
    if ($cat === null) { return true; }                      // service unreachable and no earlier copy: the editorial date alone decides
    foreach ($cat['items'] as $item) {
        if (($item['slug'] ?? '') === $post->post_name) { return ($item['status'] ?? '') === 'live'; }
    }
    return false;                                            // not in the catalogue at all
}

add_action('template_redirect', function () {
    if (!is_singular('weam_integration')) { return; }
    $post = get_queried_object();
    if ($post instanceof WP_Post && !weam_integration_page_is_public($post)) {
        global $wp_query;
        $wp_query->set_404();
        status_header(404);
        nocache_headers();
    }
});
