 jQuery(function($) { // DOM is now read and ready to be manipulated

    $("nav.navigation div.nav-links a").addClass("btn btn-collored-dark");

    //Tab to top
    $(window).scroll(function() {
    	if ($(this).scrollTop() > 1){  
    		$('.scroll-top-wrapper').addClass("show");
    	}
    	else{
    		$('.scroll-top-wrapper').removeClass("show");
    	}
    });
    $(".scroll-top-wrapper").on("click", function() {
    	$("html, body").animate({ scrollTop: 0 }, 600);
    	return false;
    });


    $('.navbar .dropdown').hover(function() {
    	$(this).find('.dropdown-menu').first().stop(true, true).slideDown(150);
    }, function() {
    	$(this).find('.dropdown-menu').first().stop(true, true).slideUp(105)
    });

    equalheight = function(container){
    	var currentTallest = 0,
    	currentRowStart = 0,
    	rowDivs = new Array(),
    	$el,
    	topPosition = 0;
    	$(container).each(function() {

    		$el = $(this);
    		$($el).height('auto')
    		topPostion = $el.position().top;

    		if (currentRowStart != topPostion) {
    			for (currentDiv = 0 ; currentDiv < rowDivs.length ; currentDiv++) {
    				rowDivs[currentDiv].height(currentTallest);
    			}
	     rowDivs.length = 0; // empty the array
	     currentRowStart = topPostion;
	     currentTallest = $el.height();
	     rowDivs.push($el);
		 } else {
		 	rowDivs.push($el);
		 	currentTallest = (currentTallest < $el.height()) ? ($el.height()) : (currentTallest);
		 }
		 for (currentDiv = 0 ; currentDiv < rowDivs.length ; currentDiv++) {
		 	rowDivs[currentDiv].height(currentTallest);
		 }
		});
	}

    $(window).load(function() {
    	equalheight('.eq-blocks');
    });


    $(window).resize(function(){
    	equalheight('.eq-blocks');
    });


	// create the back to top button
	$('body').prepend('<a href="#" class="back-to-top"> <span class="glyphicon glyphicon-menu-up" aria-hidden="true"></span></a>');

	// change the value with how many pixels scrolled down the button will appear
	var amountScrolled = 200;

	// Show and hide button deppending of the amountScrolled mark
	$(window).scroll(function() {
		if ( $(window).scrollTop() > amountScrolled ) {
			$('a.back-to-top').fadeIn('slow');
			
		} else {
			$('a.back-to-top').fadeOut('slow');
			
		}
	});

	// Animation of the back-to-top action
	$('a.back-to-top').click(function() {
		$('html, body').animate({
			scrollTop: 0
		}, 700);
		return false;
	});

	// Script pra animar âncora HTML genericamente
	$(function() {
		$('a[href*="#"]:not([href="#"])').click(function() {
		  if (location.pathname.replace(/^\//,'') == this.pathname.replace(/^\//,'') && location.hostname == this.hostname) {
		    var target = $(this.hash);
		    target = target.length ? target : $('[name=' + this.hash.slice(1) +']');
		    if (target.length) {
		      $('html, body').animate({
		        scrollTop: target.offset().top
		      }, 1000);
		      return false;
		    }
		  }
		});
	});
	
});