<?php
/**
 * FILE: wordpress/wp-content/themes/weam/page-templates/template-integrations.php
 * DOES: Page template for /integrations/: the full connector wall with category filters.
 * HOLDS: Breadcrumb, the one h1 and an intro (weam_page_data), the wall container used by integrations.js, and a closing CTA pair.
 */
/* Template Name: Integrations */
defined('ABSPATH') || exit;
$d = weam_page_data('integrations');
$cat = weam_catalogue();
$facts = [['Connectors listed', (string) count($cat['items'] ?? [])], ['Categories', (string) count($cat['categories'] ?? [])], ['Access', 'Read-only by default'], ['Status', 'Called live only once seen to sync']];
get_header();
get_template_part('template-parts/page-hero', null, [
    'crumbs' => [['Home', home_url('/')], ['Integrations', '']], 'eyebrow' => 'Integrations', 'h1' => (string) $d['h1'], 'lede' => (string) $d['lede'], 'answer' => (string) ($d['answer'] ?? ''), 'facts' => $facts,
]);
get_template_part('template-parts/section-integrations-wall');
get_template_part('template-parts/section-close', null, ['h2' => 'Do not see your tool?', 'lede' => 'Tell us what you run. If it is not on the list, we will say honestly whether and when we can connect it.', 'where' => 'integrations']);
get_footer();
