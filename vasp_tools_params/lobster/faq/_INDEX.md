# FAQ（常见问题）

来自 `Lobster_FAQ_6.0.0.pdf`。

### 1. [Where can I download LOBSTER?](Q01.md)

G o to http://www.cohp.de and click the Download tab !

### 2. [I haveaproblem downloading LOBSTER fromthe website, what](Q02.md)

should I do? Try a different browser. Please also check your download folder to avoid downloading dozens of LOBSTER executables, your LOBSTER files could be there already! I f the probl em persists, please contact us!

### 3. [WillI be informed ifthenew versionof LOBSTERis released?](Q03.md)

If you gave us a correct email address the first time you downloaded LOBSTER, we will automatically inform you about a new release. A correct email address really is a good idea ! In the future, we plan to inform everybody through LOBSTER’s mailing list, so please consider to send a short message (using the subject “subscribe) for registration at cohp - request@lists.rwth - aachen.de. Thank you. 2…

### 4. [How largeisthe WAVECAR file that LOBSTER can handle?](Q04.md)

Theoretically LOBSTER could process files of any size. I n reality, however, LOBSTER is still subject to the limitation of your operating and file system. But don’t worry; modern computers nowadays can handle files as large as terabytes, so, yeah, LOBST ER can digest your big files, too.

### 5. [The trick to generate the full k-mesh in VASP with the non-](Q05.md)

collinear setup and interrupting the calculating with Ctrl - C is a bit cumbersome, is there a better way to do it? Since LOBSTER 1.2 we don’t use this trick anymore; instead, we now require users to s pecify ISYM = ‒ 1 or ISYM = 0 in their INCAR file for their VASP calculations. O nce finished, you can proceed directly with LOBSTER.

### 6. [The orbital I set up in lobsterindoesn’t exist in thebasis Bunge,](Q06.md)

what should I do? You may want to check if the orbital is available in other bases, such as Koga or pbeVaspFit2015. Starting with LOBSTER 5.0, even a flexible STO basis can be used to add arbitrary basis functions.

### 7. [Can I use LOBSTER with DFT data fromWien2k?](Q07.md)

No t directly, because Wien2k is an FLAPW code, not a plane - wave code. P lease refer to the LOBSTER manual and the d etailed theory described in our website http://www.cohp.de. For understanding all the differences between the various approaches, please check, e.g., “Computational Chemistry of Solid State Materials” by R. Dronskowski, Wiley - VCH (2005). Nonetheless, please see the next question…

### 8. [Once in a while, I use the good-ol’ #$€%& electronic-structure](Q08.md)

code to model a molecule (a surface, etc.), can LOBSTER help me in analyzing the results? In principle, yes ! Starting with LOBSTER 5.0, you may specify a generic electronic - structure input such as to make LOBSTER read any kind of electronic - structure data. Please have a look at the example files. As of LOBSTER 5.1, you even can tell LOBSTER to treat any number of atoms as a discrete molecule,…

### 9. [I need to run LOBSTER several times for the same system but with different setups, is there an efficient way to do that?](Q09.md)

Yes, certainly there is. Use the keyword saveProjectionToFile and loadProjectionFromFile to save and load your projection result with a given basis. In this way, when you rerun LOBSTER, it will skip the projection part (which usually takes the most time) and go directly to the post - projection part using different parameters you have chosen.

### 10. [Is it possible to calculate the total number of electrons(gross](Q10.md)

Mulliken population) associated to an atom with LOBSTER? Yes, eventually it is. In earlier versions of LOBSTER, such data were not provided directly, but the newest version provides a file named GROSSPOP.lobster list ing the Mulliken and Löwdin gross population s orbitalwise for every atom. The output for the GROSSPOP.lobster file is calculated by default. There is also another file dubbed CHARGE.…

### 11. [What aretheseMulliken and Löwdin charges? Are they](Q11.md)

somehow related to Bader charges? Good question! When plane - wave electronic - structure data could not be exactly projected to atomic orbitals, one way to derive charges was to chop the electron density into individual (atomic) contributions, the afor e mentioned Bader approach. Now that LOBSTER is available, well - established quantum - chemical charges directly derived from the wavefunction (t…

### 12. [I set up some“background electrons”in my VASP calculation.](Q12.md)

Will LOBSTER be able to include these electrons in the LOBSTER result? Certainly! I n principle, the projection done in LOBSTER is independent of the number of electrons. The number of electrons, as in all electronic - structure calculations, is important in determining the Fermi level (recall that the DOS energy integral u p to the F ermi level must equal the total number of electrons in the syst…

### 13. [Iam tryingto get COOPorCOHPor COBIbetweena metal atom](Q13.md)

and a non - atomic orbital in some weird compound. Is there is a way to includ e a non - atomic orbital in lobster? N o, currently there's no way to do that since such orbitals (without a proper nuclear charge) are not available in LOBSTER. In other words, every orbital available (Bunge, Koga, and pbeVaspFit2015) always corresponds to an atom. This is fine unless you have an electride where some e…

### 14. [Is it possible to calculate theprojection of the subset of the](Q14.md)

PAW - based states? N o, currently there's no way to do that. That kind of calculations can be done with a so - called Wannier - functions method which is not yet implemented in LOBSTER.

### 15. [Is it possible to project to molecular instead of atomic orbitals?](Q15.md)

Yes, you can! Starting with LOBSTER 5.0, this highly useful tool has been implemented, just look for the printLmosOnAtoms keyword. Starting with LOBSTER 5.1, you can also project straightforwardly to any kind of fragment orbitals, please check for the molecule keyword !

### 16. [Does the value of sigma in INCAR affect my LOBSTER results?](Q16.md)

As written in LOBSTER’s manual, the counterpart parameter of sigma in LOBSTER is gaussianSmearingWidth which has its own default value and overwrite s the sigma value from VASP. Therefore, the sigma value in INCAR w ill not affect your LOBSTER results at all. 3 Executing LOBSTER

### 17. [It seems that LOBSTER runs foreveron my computer. How long](Q17.md)

is LOBSTER sup posed to finish a calculation? It certainly dep ends on the size of your system; the bigger your system is, the long er it will take. However, you can make use of the multithreading feature to speed up your calculation by setting up OMP_NUM_THREADS to the requested number of cores (see

### 18. [I’ve got a ‘Segmentation fault (core dump)’error. What shouldI](Q18.md)

do? F irst of all, please make sure you have the ne cessary input files for LOBSTER. S econd, check if you set all of the (DFT and LOBSTER) parameters correctly. If you’ ve made sure that everything is fine, do not hesitate to send us all your calculation so we can take a look at it!

### 19. [I get an error telling me LOBSTER unable to determine which program was used for the quantum-chemical calculation. What](Q19.md)

did I do wrong? Please check if some of the DFT output files needed by LOBSTER are empty or incomplete. If so, r erun your DFT calculation and make sure all the files have been completely written to disk by your DFT program. See manual Sections 4.4.5, 4.5.1, and 4.6.1 for more details concerning those files needed by LOBSTER.

### 20. [What libraries should I have in my machine in order to run LOBSTER?](Q20.md)

LOBSTER is compiled statically with the needed libraries and, therefore, does not have runtime libraries dependencies. YES!

### 21. [Can I run LOBSTER with MPI runtime?](Q21.md)

No, LOBSTER is only equipped with openMP to run in parallel.

### 22. [When I run LOBSTER, it consumes most of my CPU resources, but I have some other programs that need the resources,too.](Q22.md)

How do I fix this? Quite often, OMP_NUM_THREADS (i.e., the variable used by openMP for parallelization) ha s not been set to some default value; hence, as described in the manual, LOBSTER will use as many CPU cores as possible and eventually dominate your computer. To limit the number of CPU cores used by LOBSTER, y ou should set the variable OMP_NUM_THREADS manually before executing LOBSTER. Plea…

### 23. [I tried running LOBSTER with one of the example cases, but I got errors saying it can’t detectthePAWprogramwhich I used.](Q23.md)

What did I do wrong? First of all, the examples only come with input files for DFT calculations. Therefore, users firstly need to run DFT calculations with those examples because LOBSTER will need DFT output data for detecting the DFT program and doing the projection. Otherwise, LOBSTER will give error because DFT output data are not available.

### 24. [I tried the keyword “BWDFCOHP”, but why didn’t LOBSTER output the result?](Q24.md)

In order to activate the keyword "BWDFCOHP", you also need to put the keywor d "BWDF" in lobsterin. We will see if we can improve this part in the future so that "BWDFCOHP" doesn't have to depend on "BWDF".

### 25. [I have downloaded the current version of LOBSTER, but I can’t open it. How can I solve this problem?](Q25.md)

LOBSTER is un like other computer programs (e.g., Word) that run by double - clicking it. Instead, LOBSTER runs through a program called terminal - shell (or prompt in Microsoft Windows). Please print the manual and carefully study Sections 1.1 and 1.7 for more details.

### 26. [Can I run LOBSTER on a GPU machine?](Q26.md)

In principle, yes, you can! However, you won ’ t get plenty of parallelization benefits from the GPU since the parallelization in LOBSTER is done using openMP mak ing advantages from multi - core CPU machines.

### 27. [My LOBSTER calculation stopped in the middle and gave me](Q27.md)

the following error message “ failed mapping file: Cannot allocate memory: …”. What should I do to fix this? This problem happens because your computer may have run out of memory to run your calculation. Try to find another computer with much more memory to run your calculation – or try a smaller system first.

### 28. [I run LOBSTER using the following command “mpirun-n1](Q28.md)

lobster - 3.2.0 ” but I got an error. What did I do wrong? As mentioned before, LOBSTER is only equipped with openMP while the command “mpirun” belongs to MPI, hence the error. Please remove “ mpirun - n 1 ”.

### 29. [My LOBSTER calculation finished with the following error “ERROR: Could not determine record-length scaling factor.”. Is](Q29.md)

it a bug? No, it is n o t; most likely this is caused by your VASP setup by which you carried out a non - static calculation. Please set up “NSW = 0” in your INCAR and you are good to go. 4 Calculations & R esults

### 30. [IpCOHP doesn’tstart from zero, what’s wrong?](Q30.md)

Most probably there are still energy states outside the energy window you set. I f you decrease the lower value of the energy window, i.e., COHPstartEnergy, you will eventually see these states.

### 31. [Can I do COOP,COHP,orCOBIanalysis of spin-polarized](Q31.md)

systems? Yes, certainly you can, although for the spin - polarized cases, COHP is more strongly suggested than COOP since the Hamilton an matrix is spin - dependent while the overlap matrix is not. COBI is fine as well. This is how the chemical theory of itinerant magnetism (see Appendix of LOBSTER’s manual) started.

### 32. [Can LOBSTER deal with spin-orbitcalculations?](Q32.md)

No, the current version still cannot handle such calculations. To a very good approximation, the spin - orbit impact on chemical bonding is quite small.

### 33. [Should I be worried aboutthe “orthonormality” warnings?](Q33.md)

It really depends on how big the accuracy and the charge s pilling are; if both are ‘relatively’ small then you’re ‘relatively’ OK.

### 34. [CanLOBSTERprocess data of DFT+Ucalculations?](Q34.md)

Yes, certainly it can. However, how good LOBSTER deals with such calculations depends on the case in question.

### 35. [How to askLOBSTERto calculate pCOHP for many (selective)](Q35.md)

bonds ? There are two ways to do this: Firs t, you can add the bond s manually by using the keyword cohpBetween. Second, you can automatically generate many pairs using the keyword cohpGenerator. S ee the manual for details of the keywords.

### 36. [How do I get pCOHP of orbitals of the same kind, say pCOHP of s and p, instead of s and px?](Q36.md)

First you do the LOBSTE R calculation with the keyword orbitalwise (see the manual), then sum pCOHPs of th e orbitals of interest by hand.

### 37. [I have got a very big total spilling, how serious is theerror? Can](Q37.md)

I trust the result? If you’ve got a small charge spilling and you do not see any other problems (for instance, any unphysical spikes in pCOHPs), you can trust your result. A big total spilling is usually not a serious problem, but concerning pCOHP there is a chance that the spilling of unoccupied bands influence s your results below the Fermi level.

### 38. [What is the difference between total spilling and charge](Q38.md)

spilling? The former is the average of spillings over all bands (occupied and unoccupied) whereas the latter is over occupied bands only. Hence, a large charge spilling is far more critical than a large total spilling.

### 39. [What does ‘eF’ mean in ICOHPLIST.lobster?Is it the unit of](Q39.md)

ICOHP? No, ‛ eF’ is not the unit of ICOHP but indicate s the F ermi level, meaning that ICOHP has been calculated up to the highest occupied level, i.e., eF. The unit of ICOHP is eV because it is the energy integral of COHP.

### 40. [My spilling is already small, but I want an evensmaller spilling,](Q40.md)

is ther e a way to do that? Yes, there is: you may decrease your charge spilling by changing your basis or including more orbitals lying higher in energy. Don’t forget to match the number of your bands with the number of orbitals, though.

### 41. [What is the maximum value of the charge spilling to still be considered good?](Q41.md)

Typically, the charge spilling of 5% could still be considered good but it strongly depends on the complexity of the struct ure in question; usually, the more complex the structure is, the larger the charge spilling would be. Even though the spilling may be 5% or so, please note that LOBSTER will recover all the electrons, unlike in “normal” plane - wave theory where some density is typically lost…

### 42. [I don’t know how to read the data presented in my COOPCAR.lobster & COHPCAR.lobster, could you kindly describe to methe format of these two files?](Q42.md)

Please look at LOBSTER ’s fabulous manual, all formats are described in detail in Section 3 “ Output and Visualization ”.

### 43. [How does COOP differ from COHP?Howabout COBI?](Q43.md)

COOP is weighted by the elements of the overlap matrix whereas COHP by the elements of the Hamiltonian matrix. COBI is weighted by the density matrix.

### 44. [I run LOBSTER and it finisheswithout any errors. However,](Q44.md)

although COOPCAR.lobster is genera ted, COHPCAR.lobster is not. What is wrong with my calculation? This is a general issue happen ing when the number of orbitals used for the projection is larger than the number of the bands in question. In order to generate COHP, the number of bands has to be equal to or larg er than the number of orbitals used for the projection. That being said, you either need…

### 45. [If the integrated COOP can be regarded as a“bond population”,](Q45.md)

what do we say about the integrated COHP? How about COBI? W h ile the integrated COOP (ICOOP) is indeed the “ bond population ” and tells you how many electrons are found in this particular bond, the integrated COHP (ICOHP, measured in eV) tells you how much this bond contributes to the band - structure energy, i.e., the sum of the

### 46. [I want to get pCOHP betweenindividualorbitals instead of](Q46.md)

between atoms. Should this be obtained by setting up the orbital in question only with the basisFunctions keyword? No! T he basisFunctions keyword is used for the projection; the partial setup of orbitals for projection, however, will lead to an incorrect reconstruction of the original wavefunctions. The idea of the projection in LOBSTER is to use a set of localized orbitals that is minimal, yet “…

### 47. [Whyisthe real-space Hamiltonian not Hermitian?](Q47.md)

The Hamiltonian is actually Hermitian up to some decimal digits. We realize d, however, that sometimes the precision was n’t perfect due to the implemented numerical method. Therefore, since LOBSTER 3.0.0 we implement ed a new numerical method that ensures the hermiticity of the calculated Hamiltonian.

### 48. [I run a LOBSTER calculation and got a small charge spilling. However,why did LOBSTER produce inpCOHP some anti-](Q48.md)

bonding interactions which are not supposed to be there? A small charge spilling does not ensure the “right” results. It is the completeness of the basis that is more crucial in LOBSTER calculations. Moreover, an incomplete basis set may produce unphysical interactions, like in this case. So, try to include more basis functions to see if the basis set can be made more “complete”, and thus produce …

### 49. [Can Icompare interactions from different systems?](Q49.md)

You may do so, but be cautious by making sure that DFT data from different systems are obtained using the same pseudopotentials, same functionals, same basis sets, etc. Also, make sure you use the same basis set s for the same atoms.

### 50. [I’ve gotawarningmessageabout the accuracy of my PAW band](Q50.md)

wavefunctions ’ orthonormality, what should I do? This nuisance originate s from your DFT calculation, meticulously detected (but not caused) by LOBSTER. In pure theory the PAW wavefunctions have to be orthonormal but numerically they may deviate from this ideal situation. As long as the deviation is smaller than the criterion set in LOBSTER, th e above wa r ning w ill not pop up. E xperience show…

### 51. [In what operating systems can I run LOBSTER?](Q51.md)

We have provided LOBSTER with binaries that can be run on Li nux, Windows, and OS X machines. Linux is the best choice, we believe.

### 52. [Can LOBSTER run on Mac OSX?](Q52.md)

Certainly. The package comes with three binaries each for different operating systems; Linux, Mac O S X, and Windows. Just make sure you have the latest version of your operating system.

### 53. [Why can’t theMacversion of LOBSTER run on my Mac?](Q53.md)

LOBSTER is always compiled using the newest version of OS X, so please make sure your Mac, too, has the most updated version of OS X! If you can’t update your Mac, use a virtual machine and ru n the Linux version of LOBSTER!

由 `fetch_lobster.py` 自动生成。