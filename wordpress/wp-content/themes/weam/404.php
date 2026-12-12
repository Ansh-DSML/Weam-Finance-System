<?php
/**
 * FILE: wordpress/wp-content/themes/weam/404.php
 * DOES: The page shown when an address does not exist, including connector and case-study pages that are not public yet (Task 10.1).
 * HOLDS: A plain explanation, links to the main pages, the two CTAs, and the 404 status (set by WordPress; Weam_SEO adds noindex).
 */
defined('ABSPATH') || exit; get_header(); ?>
<section class="sec sec--white"><div class="wrap">
  <h1 class="page-title">We cannot find that page</h1>
  <p class="sec__lead">The address may be old or mistyped. These pages will get you back on track.</p>
  <div class="prose page-block">
    <ul>
      <?php foreach (weam_menu_items('primary') as [$label, $url]) : ?><li><a href="<?php echo esc_url($url); ?>"><?php echo esc_html($label); ?></a></li><?php endforeach; ?>
      <li><a href="<?php echo esc_url(home_url('/')); ?>">Home</a></li>
    </ul>
  </div>
  <p class="ctas ctas--start"><?php weam_ctas('not-found'); ?></p>
</div></section>
<?php get_footer();
