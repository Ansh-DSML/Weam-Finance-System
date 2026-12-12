<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/tier/how.php
 * DOES: "How it is delivered": an animated diagram (a hub of modules for 100 or fewer; a layer on top of your systems for over 100), the three delivery words, and what the tier promises.
 * HOLDS: Inline SVG built in a loop; the lines flow with CSS animation, which stops for visitors who ask for reduced motion (tier.css). The diagram is decorative, so the text beside it carries the meaning.
 */
defined('ABSPATH') || exit;
$tier = $args['tier']; $m = $args['meta']; $t = $args['data'];
?>
<section class="sec sec--white tier-how" id="how"><div class="wrap">
  <div class="sec__head"><div><div class="sec__eyebrow">How it is delivered</div><h2><?php echo $tier === 'over-100' ? 'A layer on top. Your systems stay the system of record.' : 'One platform. The whole finance function.'; ?></h2></div>
    <p><?php echo esc_html($m['promise']); ?></p></div>
  <div class="tier-how__grid">
    <figure class="diagram" data-rise>
    <?php if ($tier === 'over-100') : ?>
      <svg viewBox="0 0 760 430" role="img" aria-label="Diagram: your ERP, CRM, field-service, payroll and bank systems feed read-only into the FinanceOS layer, which sends exceptions with owners and drafts to approve to your team." focusable="false">
        <g class="dg-top"><rect x="170" y="8" width="420" height="58" class="dg-box dg-box--soft"/><text x="380" y="34" class="dg-t dg-t--b">Your finance team and franchise owners</text><text x="380" y="53" class="dg-t dg-t--s">Exceptions with named owners. Drafts to approve.</text></g>
        <g class="dg-flow"><path d="M300 150V66M380 150V66M460 150V66" pathLength="1" class="dg-line dg-line--up"/></g>
        <g class="dg-layer"><rect x="40" y="150" width="680" height="120" class="dg-box dg-box--accent"/>
          <text x="380" y="180" class="dg-t dg-t--w">FinanceOS intelligence layer</text>
          <?php foreach (['Connect', 'Consolidate', 'Reconcile', 'Flag and automate'] as $i => $v) : $x = 66 + $i * 166; ?>
            <rect x="<?php echo $x; ?>" y="198" width="150" height="48" class="dg-chip"/><text x="<?php echo $x + 75; ?>" y="228" class="dg-t dg-t--c"><?php echo esc_html($v); ?></text>
          <?php endforeach; ?></g>
        <g class="dg-flow"><path d="M105 346V270M255 346V270M380 346V270M505 346V270M655 346V270" pathLength="1" class="dg-line dg-line--up"/></g>
        <text x="380" y="316" class="dg-t dg-t--s dg-t--ink">Read-only. Writes back only where you approve.</text>
        <g class="dg-sys"><?php foreach (['ERP and accounting', 'CRM and franchise', 'Field service', 'Payroll and HR', 'Bank and cards'] as $i => $s) : $x = 30 + $i * 140; ?>
          <rect x="<?php echo $x; ?>" y="346" width="130" height="64" class="dg-box"/><text x="<?php echo $x + 65; ?>" y="372" class="dg-t dg-t--b dg-t--sm"><?php echo esc_html($s); ?></text><text x="<?php echo $x + 65; ?>" y="392" class="dg-t dg-t--s">stays as is</text>
        <?php endforeach; ?></g>
      </svg>
    <?php else :
        $nodes = ['General ledger', 'Royalty engine', 'Brand fund', 'Payables', 'Tax readiness', 'Reporting and BI', 'AI assistant', 'Franchisee portal'];
        ?>
      <svg viewBox="0 0 760 430" role="img" aria-label="Diagram: FinanceOS at the centre, connected to the general ledger, royalty engine, brand fund, payables, tax readiness, reporting, AI assistant and franchisee portal." focusable="false">
        <g class="dg-flow"><?php foreach ($nodes as $i => $n) : $a = deg2rad($i * 45 - 90); $x = 380 + cos($a) * 270; $y = 205 + sin($a) * 150; ?>
          <path d="M380 205L<?php echo round($x, 1); ?> <?php echo round($y, 1); ?>" class="dg-line dg-line--in" style="--i:<?php echo $i; ?>"/>
        <?php endforeach; ?></g>
        <?php foreach ($nodes as $i => $n) : $a = deg2rad($i * 45 - 90); $x = 380 + cos($a) * 270; $y = 205 + sin($a) * 150; ?>
          <g class="dg-node" style="--i:<?php echo $i; ?>"><rect x="<?php echo round($x - 70, 1); ?>" y="<?php echo round($y - 20, 1); ?>" width="140" height="40" class="dg-box"/><text x="<?php echo round($x, 1); ?>" y="<?php echo round($y + 5, 1); ?>" class="dg-t dg-t--b dg-t--sm"><?php echo esc_html($n); ?></text></g>
        <?php endforeach; ?>
        <circle cx="380" cy="205" r="70" class="dg-core"/><circle cx="380" cy="205" r="70" class="dg-pulse"/>
        <text x="380" y="200" class="dg-t dg-t--w">FinanceOS</text><text x="380" y="222" class="dg-t dg-t--w dg-t--s">one platform</text>
        <rect x="150" y="398" width="460" height="28" class="dg-box dg-box--dash"/><text x="380" y="417" class="dg-t dg-t--s dg-t--ink">Connectors for franchisees who keep their own tools</text>
      </svg>
    <?php endif; ?>
    </figure>
    <div class="tier-how__side">
      <h3>Three ways a feature is delivered</h3>
      <ul class="legend">
        <li><span class="badge badge--native">Native</span><p>We build and run it. At 100 locations or fewer it is the system of record or the primary workflow.</p></li>
        <li><span class="badge badge--both">Native + Overlay</span><p>Native for your own workflow, plus connectors for franchisees who keep their own tools.</p></li>
        <li><span class="badge badge--overlay">Overlay</span><p>Runs on top of your existing systems, reading from them and writing back only where you approve.</p></li>
      </ul>
      <p class="tier-how__who"><b>Who this is for.</b> <?php echo esc_html($m['who']); ?></p>
      <p class="tier-how__other"><a class="text-link" href="<?php echo esc_url(home_url($m['other_url'])); ?>"><?php echo esc_html($m['other_label']); ?></a></p>
    </div>
  </div>
</div></section>
