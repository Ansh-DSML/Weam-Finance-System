<?php
/**
 * FILE: wordpress/wp-content/themes/weam/header.php
 * DOES: Prints the document head and the site header (wordmark, nav, the two CTAs, and a Menu button on phones).
 * HOLDS: A skip-to-content link (first tab stop), on the front page the header gets the --hero modifier so only the wordmark and the two CTAs show.
 *       The nav comes from weam_render_menu('primary') (an editor-built menu or the defaults); on phones a details element (no script) shows the same links.
 */
defined('ABSPATH') || exit;
$logo = weam_logo_url('company', 'weam');
?><!doctype html>
<html <?php language_attributes(); ?>>
<head>
<meta charset="<?php bloginfo('charset'); ?>">
<meta name="viewport" content="width=device-width,initial-scale=1">
<?php wp_head(); ?>
</head>
<body <?php body_class(); ?>>
<?php wp_body_open(); ?>
<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header<?php echo is_front_page() ? ' site-header--hero' : ''; ?>">
  <div class="site-header__in">
    <a class="brand" href="<?php echo esc_url(home_url('/')); ?>" aria-label="Weam home">
      <?php if ($logo) : ?><img src="<?php echo esc_url($logo); ?>" alt="Weam"><?php else : ?>weam<?php endif; ?>
    </a>
    <nav class="nav" aria-label="Primary"><?php weam_render_menu('primary'); ?></nav>
    <div class="site-header__cta">
      <a class="btn btn--book btn--sm" data-cta="book" data-where="header" href="<?php echo esc_url(weam_cta_url('book')); ?>">Book a call</a>
      <a class="btn btn--outline btn--sm" data-cta="pilot" data-where="header" href="<?php echo esc_url(weam_cta_url('pilot')); ?>">Request a pilot</a>
    </div>
    <details class="mnav">
      <summary>Menu</summary>
      <nav aria-label="Menu"><?php weam_render_menu('primary'); ?><a data-cta="pilot" data-where="menu" href="<?php echo esc_url(weam_cta_url('pilot')); ?>">Request a pilot</a></nav>
    </details>
  </div>
</header>
<main id="main">
