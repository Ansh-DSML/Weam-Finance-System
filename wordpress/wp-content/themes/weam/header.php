<?php
/**
 * FILE: wordpress/wp-content/themes/weam/header.php
 * DOES: Prints the document head and the site header: a floating glass pill (the weam|FinanceOS wordmark and the nav, each link with a "+" and a one-sentence peek on hover) and, beside it, the two CTAs as separate pills; a Menu button on phones.
 * HOLDS: A skip-to-content link (first tab stop), the top-of-page anchor (id="top" on the body, the target of the back-to-top button), a sentinel the script watches to
 *       show that button, and the wordmark: the owner's weam logo (or the plain word if the file is missing), a hairline, and FinanceOS in a regular-weight Times-style serif.
 *       The nav comes from weam_render_menu('primary') (an editor-built menu or the defaults); on phones a details element (no script) shows the same links.
 */
defined('ABSPATH') || exit;
?><!doctype html>
<html <?php language_attributes(); ?>>
<head>
<meta charset="<?php bloginfo('charset'); ?>">
<meta name="viewport" content="width=device-width,initial-scale=1">
<?php wp_head(); ?>
</head>
<body id="top" <?php body_class(); ?>>
<?php wp_body_open(); ?>
<a class="skip-link" href="#main">Skip to content</a>
<span class="to-top-sentinel" data-top-sentinel aria-hidden="true"></span>
<header class="site-header" data-site-header>
  <div class="site-header__in">
    <div class="site-header__pill">
      <a class="brand" href="<?php echo esc_url(home_url('/')); ?>" aria-label="weam|FinanceOS home"><?php echo weam_brand_mark(); ?><span class="brand__bar" aria-hidden="true"></span><span class="brand__os">FinanceOS</span></a>
      <nav class="nav" aria-label="Primary" data-nav><?php weam_render_nav('primary'); ?></nav>
    </div>
    <div class="site-header__cta">
      <a class="btn btn--outline btn--sm" data-cta="pilot" data-where="header" href="<?php echo esc_url(weam_cta_url('pilot')); ?>">Request a pilot</a>
      <a class="btn btn--book btn--sm" data-cta="book" data-where="header" aria-label="Book a call" href="<?php echo esc_url(weam_cta_url('book')); ?>">Book<span class="hide-sm"> a call</span></a>
    </div>
    <details class="mnav">
      <summary>Menu</summary>
      <nav aria-label="Menu"><?php weam_render_menu('primary'); ?><a data-cta="pilot" data-where="menu" href="<?php echo esc_url(weam_cta_url('pilot')); ?>">Request a pilot</a></nav>
    </details>
  </div>
</header>
<main id="main" tabindex="-1">
