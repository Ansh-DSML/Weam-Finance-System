<?php
/**
 * FILE: wordpress/wp-content/themes/weam/404.php
 * DOES: The page shown when an address does not exist, including connector and case-study pages that are not public yet (Task 10.1).
 * HOLDS: A plain explanation, links to the main pages, the two CTAs, and the 404 status (set by WordPress; Weam_SEO adds noindex).
 */
defined('ABSPATH') || exit; get_header(); ?>
<?php get_template_part('template-parts/page-hero', null, ['eyebrow' => 'Error 404', 'h1' => 'We cannot find that page', 'lede' => 'The address may be old or mistyped. These pages will get you back on track.']); ?>
<section class="sec sec--white"><div class="wrap">
  <div class="prose page-block">
    <ul>
      <?php foreach (weam_menu_items('primary') as [$label, $url]) : ?><li><a href="<?php echo esc_url($url); ?>"><?php echo esc_html($label); ?></a></li><?php endforeach; ?>
      <li><a href="<?php echo esc_url(home_url('/')); ?>">Home</a></li>
    </ul>
  </div>
  <p class="ctas ctas--start"><?php weam_ctas('not-found'); ?></p>
</div></section>
<?php get_footer();
