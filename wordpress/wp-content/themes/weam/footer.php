<?php
/**
 * FILE: wordpress/wp-content/themes/weam/footer.php
 * DOES: Closes <main>, prints the footer columns and calls wp_footer().
 * HOLDS: Footer navigation, legal links, the usage-counts choice banner (hidden until consent.js finds no choice) and the footer link that reopens it, the trademark / non-affiliation line (wording needs legal sign-off, see CLAIMS_REGISTER row 18),
 *       and the copyright line.
 */
defined('ABSPATH') || exit; ?>
</main>
<footer class="site-footer">
  <div class="wrap">
    <div class="site-footer__invite">
      <div>
        <h2>Talk through<br>your numbers.</h2>
        <a class="site-footer__enquire" data-cta="book" data-where="footer" href="<?php echo esc_url(weam_cta_url('book')); ?>">Book a call <span aria-hidden="true">&#8599;</span></a>
      </div>
      <svg class="site-footer__ledger" data-ledger viewBox="0 0 780 260" aria-hidden="true" focusable="false">
        <line x1="0" y1="236" x2="780" y2="236" pathLength="1"/>
        <path d="M40 236V176H100V236M140 236V140H200V236M240 236V152H300V236M340 236V108H400V236M440 236V124H500V236M540 236V76H600V236M640 236V92H700V236" pathLength="1"/>
        <path class="hl" d="M20 190L170 150L270 164L370 112L470 130L570 62L670 78L760 28" pathLength="1"/>
      </svg>
    </div>
    <div class="site-footer__grid">
      <div><a class="brand brand--on-dark" href="<?php echo esc_url(home_url('/')); ?>" aria-label="weam.ai FinanceOS home"><?php if ($flogo = weam_logo_url('company', 'weam')) : ?><img src="<?php echo esc_url($flogo); ?>" alt="Weam" width="73" height="34"><?php else : ?>Weam<?php endif; ?><span class="brand__os">FinanceOS</span></a><p>FinanceOS by Weam: live financial intelligence for multi-location and franchise brands.</p></div>
      <div><strong>Platform</strong><br><a href="<?php echo esc_url(home_url('/platform/')); ?>">Command cards</a><br><a href="<?php echo esc_url(home_url('/integrations/')); ?>">Integrations</a></div>
      <div><strong>Solutions</strong><br><a href="<?php echo esc_url(home_url('/solutions/100-or-fewer/')); ?>">100 or fewer</a><br><a href="<?php echo esc_url(home_url('/solutions/over-100/')); ?>">Over 100</a><br><a href="<?php echo esc_url(home_url('/solutions/')); ?>">Compare both</a></div>
      <div><strong>Company</strong><br><?php weam_render_menu('footer', '<br>'); ?></div>
    </div>
    <p class="site-footer__legal" data-legal="trademarks">Product names and logos are trademarks of their respective owners. Weam is not affiliated with or endorsed by them unless stated.</p>
    <small>&copy; <?php echo esc_html(gmdate('Y')); ?> Weam (weam.ai). FinanceOS is a Weam product. All rights reserved.</small>
    <button type="button" class="linkbtn" data-consent-open>Privacy choices</button>
    <p class="sr-only" role="status" aria-live="polite" data-consent-status></p>
  </div>
</footer>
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
