(function(){
    function $(sel){ return document.querySelector(sel); }
    function $all(sel){ return Array.from(document.querySelectorAll(sel)); }


    // Auto-scroll expenses area to bottom on load
    window.addEventListener('load', function(){
      var c = document.getElementById('expenses');
      if(c){ c.scrollTop = c.scrollHeight; }
    });

    // Navbar quick panel toggle
    var navBtn = document.getElementById('navToggleBtn');
    var navPanel = document.getElementById('navPanel');
    if(navBtn && navPanel){
      navBtn.addEventListener('click', function(){
        navPanel.style.display = (navPanel.style.display === 'flex') ? 'none' : 'flex';
      });
      // close buttons inside panel
      $all('[data-close-navpanel]').forEach(function(b){ b.addEventListener('click', function(){ navPanel.style.display = 'none'; }); });
    }

    // (removed old single-button handler) - binding now applies to all buttons with data-join-path
      // Share group: copy join link to clipboard and show toast
      var shareBtns = $all('[data-join-path], #shareGroupBtn');
      var toast = document.querySelector('.ss-toast');
      function showToast(msg){
        var t = toast || document.querySelector('.ss-toast');
        if(!t){
          t = document.createElement('div');
          t.className = 'ss-toast';
          document.body.appendChild(t);
          toast = t;
        }
        t.textContent = msg || 'Link copied to clipboard';
        t.classList.add('show');
        setTimeout(function(){ t.classList.remove('show'); }, 2500);
      }

      if(shareBtns && shareBtns.length){
        shareBtns.forEach(function(shareBtn){
          // avoid attaching multiple times in case this script runs twice
          if(shareBtn.__ss_share_bound) return;
          shareBtn.__ss_share_bound = true;
          shareBtn.addEventListener('click', function(e){
            e.preventDefault();
            var path = shareBtn.getAttribute('data-join-path') || '';
            var origin = window.location.origin || (window.location.protocol + '//' + window.location.host);
            var full = origin + path;
            // Try modern clipboard API first
            if(navigator.clipboard && navigator.clipboard.writeText){
              navigator.clipboard.writeText(full).then(function(){ 
                showToast('Invite link copied!'); 
              }).catch(function(){ 
                fallbackCopy(full); 
              });
            } else {
              fallbackCopy(full);
            }
          });
        });
      }

      function fallbackCopy(text){
        var ta = document.createElement('textarea');
        ta.value = text;
        // avoid scrolling to bottom
        ta.style.position = 'fixed';
        ta.style.left = '-9999px';
        document.body.appendChild(ta);
        ta.select();
        try { 
          document.execCommand('copy'); 
          showToast('Invite link copied!'); 
        } catch(e){ 
          showToast('Copy failed — select and copy manually'); 
        }
        document.body.removeChild(ta);
      }

    // showToast defined above; no-op here
})();
