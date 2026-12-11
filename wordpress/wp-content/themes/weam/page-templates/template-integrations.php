<?php
/**
 * FILE: wordpress/wp-content/themes/weam/page-templates/template-integrations.php
 * DOES: Page template for /integrations/: the full connector wall with category filters.
 * HOLDS: Header, the wall container used by integrations.js, and a closing CTA pair.
 */
/* Template Name: Integrations */
defined('ABSPATH') || exit;
get_header();
get_template_part('template-parts/section-integrations-wall');
?>
<section class="sec sec--butter"><div class="wrap" style="text-align:center"><h2>Do not see your tool?</h2><p style="margin-top:24px"><?php weam_ctas('integrations'); ?></p></div></section>
<?php get_footer();
