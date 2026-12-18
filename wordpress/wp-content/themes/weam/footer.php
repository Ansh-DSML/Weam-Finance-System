<?php
/**
 * FILE: wordpress/wp-content/themes/weam/footer.php
 * DOES: Closes <main>, prints the Sections navigator (Home card first), the footer columns, the back-to-top button and calls wp_footer().
 * HOLDS: The Sections navigator (the same eight cards on every page, from weam_sections()), footer navigation with Home first, the legal links, the usage-counts choice banner
 *       (hidden until consent.js finds no choice) and the footer link that reopens it, the trademark / non-affiliation line (wording needs legal sign-off, see CLAIMS_REGISTER row 18),
 *       the copyright line and the back-to-top link (a plain link to #top, so it works without script).
 */
defined('ABSPATH') || exit; ?>
</main>
<section class="sections-nav" aria-labelledby="sections-h"><div class="wrap">
  <h2 id="sections-h">Sections</h2>
  <p class="sec__lead">Everything on weam|FinanceOS, one tap away.</p>
  <ul class="sections-nav__grid">
    <?php foreach (weam_sections() as $i => $s) : ?>
      <li><a class="sections-nav__card<?php echo $i === 0 ? ' sections-nav__card--home' : ''; ?>" href="<?php echo esc_url(home_url($s[1])); ?>"<?php echo is_front_page() && $i === 0 ? ' aria-current="page"' : ''; ?>><strong><?php echo esc_html($s[0]); ?></strong><span><?php echo esc_html($s[2]); ?></span></a></li>
    <?php endforeach; ?>
  </ul>
</div></section>
<footer class="site-footer">
  <?php get_template_part('template-parts/footer-trend'); ?>
  <div class="wrap site-footer__main">
    <div class="site-footer__grid">
      <div><a class="brand" href="<?php echo esc_url(home_url('/')); ?>" aria-label="weam|FinanceOS home"><?php echo weam_brand_mark(); ?><span class="brand__bar" aria-hidden="true"></span><span class="brand__os">FinanceOS</span></a><p>A finance service for franchise and multi-location brands, from the weam.ai team.</p></div>
      <div><strong>Services</strong><br><a href="<?php echo esc_url(home_url('/')); ?>">Home</a><br><a href="<?php echo esc_url(home_url('/platform/')); ?>">All services</a><br><a href="<?php echo esc_url(home_url('/integrations/')); ?>">Integrations</a></div>
      <div><strong>Your size</strong><br><a href="<?php echo esc_url(home_url('/solutions/up-to-100-locations/')); ?>">Up to 100 locations</a><br><a href="<?php echo esc_url(home_url('/solutions/over-100-locations/')); ?>">Over 100 locations</a></div>
      <div><strong>Company</strong><br><?php weam_render_menu('footer', '<br>'); ?></div>
    </div>
    <p class="site-footer__legal" data-legal="examples">Figures, charts and calculators on this site are examples on demo data or on assumptions we chose. They are not quotes, benchmarks or customer results, and your real numbers come from a pilot. The 90 days is a target we aim for, not a measured result. The catalogue of capabilities is a working draft of what we can build, not a list of live features.</p>
    <p class="site-footer__legal" data-legal="trademarks">Product names and logos are trademarks of their respective owners. weam|FinanceOS is not affiliated with or endorsed by them unless stated.</p>
    <small>&copy; <?php echo esc_html(gmdate('Y')); ?> weam.ai. All rights reserved.</small>
    <button type="button" class="linkbtn" data-consent-open>Privacy choices</button>
    <p class="sr-only" role="status" aria-live="polite" data-consent-status></p>
  </div>
</footer>
<a class="to-top" href="#top" data-to-top aria-label="Back to top"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.25" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 19V5M5 12l7-7 7 7"/></svg></a>
<section class="consent" data-weam-consent role="region" aria-labelledby="consent-h" hidden>
  <div class="consent__in">
    <div class="consent__text">
      <h2 id="consent-h">Your privacy choices</h2>
      <p>We would like to count which pages and buttons people use, so we can improve this site. The counts carry no name or email and are kept for 90 days. If you say no, the site works exactly the same. <a href="<?php echo esc_url(home_url('/privacy/')); ?>">Privacy notice</a></p>
    </div>
    <div class="consent__actions">
      <button type="button" class="consent__btn" data-consent-accept>Accept counts</button>
      <button type="button" class="consent__btn" data-consent-decline>Decline</button>
    </div>
  </div>
</section>
<?php wp_footer(); ?>
</body>
</html>
