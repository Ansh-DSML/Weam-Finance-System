<?php
/**
 * FILE: wordpress/wp-content/plugins/weam-core/includes/class-weam-rest-proxy.php
 * DOES: Server-side fallback: WordPress REST routes that sign a request with HMAC and forward
 *       it to the gateway.
 * HOLDS: POST /wp-json/weam/v1/lead/{kind}. Used when JavaScript cannot reach /api/v1 directly
 *       (for example during theme previews).
 */
defined('ABSPATH') || exit;

class Weam_REST_Proxy {
    public static function init(): void {
        add_action('rest_api_init', function () {
            register_rest_route('weam/v1', '/lead/(?P<kind>book-call|pilot)', [
                'methods' => 'POST', 'callback' => [__CLASS__, 'lead'], 'permission_callback' => '__return_true',
            ]);
        });
    }

    public static function sign(string $body): array {
        $ts  = (string) time();
        $sig = hash_hmac('sha256', $ts . '.' . $body, (string) Weam_Settings::get('hmac_secret'));
        return ['X-Weam-Timestamp' => $ts, 'X-Weam-Signature' => $sig];
    }

    public static function lead(WP_REST_Request $req) {
        $kind = $req['kind'];
        $body = wp_json_encode($req->get_json_params());
        $url  = rtrim((string) Weam_Settings::get('gateway_url', 'http://gateway'), '/') . "/api/v1/leads/$kind";
        $res  = wp_remote_post($url, [
            'timeout' => 8,
            'headers' => array_merge(['Content-Type' => 'application/json'], self::sign($body)),
            'body'    => $body,
        ]);
        if (is_wp_error($res)) {
            return new WP_Error('weam_upstream', 'Service unavailable', ['status' => 502]);
        }
        return new WP_REST_Response(json_decode(wp_remote_retrieve_body($res), true), wp_remote_retrieve_response_code($res));
    }
}
