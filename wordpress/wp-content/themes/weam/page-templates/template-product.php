<?php
/**
 * FILE: wordpress/wp-content/themes/weam/page-templates/template-product.php
 * DOES: Page template for a single command-card deep-dive (royalty engine etc.) using the four-
 *       block anatomy.
 * HOLDS: Placeholders for: live sandbox, before/after, feature matrix (100 or fewer vs over
 *       100), and a sticky CTA bar. Content comes from weam_module posts.
 */
/* Template Name: Product card */
defined('ABSPATH') || exit;
get_header(); ?>
<section class="sec sec--white"><div class="wrap">
  <h1 style="font-size:clamp(36px,5vw,64px)"><?php the_title(); ?></h1>
  <?php while (have_posts()) : the_post(); the_content(); endwhile; ?>
  <!-- TODO(phase-6): block 1 live sandbox (reconciliation service), block 2 before/after, block 3 feature matrix, block 4 sticky bar -->
</div></section>
<div class="sec sec--butter" style="position:sticky;bottom:0;padding:16px 0"><div class="wrap" style="display:flex;gap:12px;justify-content:center"><?php weam_ctas('product-bar'); ?></div></div>
<?php get_footer();
