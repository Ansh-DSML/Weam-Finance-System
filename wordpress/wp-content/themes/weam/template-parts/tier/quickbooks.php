<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/tier/quickbooks.php
 * DOES: "Everything QuickBooks offers": each QuickBooks feature from the plan comparison mapped to its FinanceOS equivalent, in five groups, with a delivery tag and a note where partners are involved.
 * HOLDS: Data from capabilities.json ('qb'). The source list was a partly clipped summary, so the section says to confirm any detail before relying on it.
 */
defined('ABSPATH') || exit;
$cap = weam_cap();
$n = array_sum(array_map(fn($g) => count($g['rows']), $cap['qb'] ?? []));
?>
<section class="sec sec--white tier-qb" id="quickbooks"><div class="wrap">
  <div class="sec__head"><div><div class="sec__eyebrow">QuickBooks parity</div><h2>Everything QuickBooks offers, and where it lives here.</h2></div>
    <p><?php echo (int) $n; ?> QuickBooks capabilities, each mapped to a module. Anything that moves money, runs payroll or files tax uses a licensed partner.</p></div>
  <div class="qb">
    <?php foreach ($cap['qb'] as $g) : ?>
    <article class="qbcard" data-rise>
      <h3><?php echo esc_html($g['group']); ?> <small><?php echo count($g['rows']); ?></small></h3>
      <ul>
        <?php foreach ($g['rows'] as $r) : $partner = stripos($r['delivery'], 'partner') !== false; ?>
        <li><span class="qb__f"><?php echo esc_html($r['feature']); ?></span>
          <span class="qb__m">Module <?php echo esc_html($r['modules']); ?></span>
          <span class="tag <?php echo $partner ? 'tag--partner' : 'tag--native'; ?>"><?php echo esc_html($r['delivery']); ?></span>
          <?php if ($r['note'] !== '') : ?><small class="qb__n"><?php echo esc_html($r['note']); ?></small><?php endif; ?></li>
        <?php endforeach; ?>
      </ul>
    </article>
    <?php endforeach; ?>
  </div>
  <p class="qb__not"><b>Not replicated.</b> <?php echo esc_html($cap['qb_not']); ?></p>
  <p class="sec__note">The QuickBooks list comes from a summary of a plan comparison and was partly clipped. Confirm any detail before relying on it.</p>
</div></section>
