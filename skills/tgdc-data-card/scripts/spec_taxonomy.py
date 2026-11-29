"""Static format knowledge for the data format specification.

Everything here is a fixed table or a pure function of a file name and a few
measured facts. File names are inspected only to choose a category; they never
reach any output.
"""
import math
import re
import unicodedata
from functools import lru_cache
from pathlib import PurePosixPath

DOCUMENTS = 'Documents (text: Word, PDF with text layer, plain text)'
SCANNED = 'Scanned documents (image-only PDF, TIFF)'
SPREADSHEETS = 'Spreadsheets and financial models'
PRESENTATIONS = 'Presentations'
CAD = 'CAD and engineering drawings'
PHOTOS = 'Photos and images'
AUDIO_VIDEO = 'Audio and video'
EMAIL = 'E-mail messages and mailbox files (incl. per-message metadata)'
ESIGNED = 'E-signed document packages (CAdES .p7s / .p7m)'
ARCHIVES = 'Compressed archives (ZIP / RAR / 7z)'
STRUCTURED = 'Structured data files (XML, JSON, database / application data)'
CREDENTIALS = 'Credential and key files: certificates, key stores, password files (counted, never parsed)'
SYSTEM = 'System and temporary files'
SOURCE = 'Software and website source code (scripts, style sheets, fonts)'
PROGRAMS = 'Programs and installers'
OTHER = 'Other formats'

CATEGORIES = [DOCUMENTS, SCANNED, SPREADSHEETS, PRESENTATIONS, CAD, PHOTOS, AUDIO_VIDEO, EMAIL, ESIGNED,
              ARCHIVES, STRUCTURED, CREDENTIALS, SYSTEM, SOURCE, PROGRAMS, OTHER]

NO_EXTENSION = '(no extension)'
IRREGULAR_EXTENSION = '(other / irregular extension)'

_EXTENSION_GROUPS = {
    DOCUMENTS: 'pdf doc docx docm dot dotx dotm rtf odt ott txt md html htm xhtml mht wpd wps pages tex one epub djvu xps oxps',
    SCANNED: 'tif tiff',
    SPREADSHEETS: 'xls xlsx xlsb xlsm xlt xltx xltm xlam ods csv tsv numbers',
    PRESENTATIONS: 'ppt pptx pptm pps ppsx potx potm ppam odp key',
    CAD: ('dwg dxf dgn dws dwt dwf dwfx shx skp ctb stb pc3 lin pat step stp iges igs stl ifc rvt rfa ipt iam idw '
          'sldprt sldasm slddrw 3dm 3ds fcstd sat vwx shp prj catpart catproduct x_t x_b obj fbx dae 3mf nwd nwc '
          # Native parts, assemblies and drawings: NX and Creo, Solid Edge, Fusion, Cimatron, CATIA, FreeCAD, KOMPAS-3D
          'prt asm drw par psm dg f3d elt catdrawing fcmacro fcstd1 fcbak m3d a3d cdw frw '
          # BIM and residential design models, lightweight and visualization models
          'pln db1 plan caproj layout cgr 3dxml jt zprj blend blend1 '
          # Point clouds
          'rcp rcs e57 tzf fls las laz pts ptx '
          # CAM projects and parts: PowerMill, Mastercam, SolidCAM, CATIA
          'pmlprj pmlprjz pmlent pmlpar pmldat pmlobj pmllst pmlmz pmlblk mcx mcx-5 mcx-6 mcx-7 mcx-8 mcx-9 mcam prz catprocess '
          # CAE analyses, input decks, meshes and results: CATIA, Simcenter, Abaqus, COMSOL, Fluent, Ansys, Nastran, LS-DYNA,
          # CalculiX, SolidWorks Simulation
          'catanalysis catanalysisresults catanalysiscomputations sim cae mph cas wbpj wbpz inp cdb nas k fem msh '
          'odb op2 f06 frd cwr jnl '
          # Electrical design: EPLAN
          'zw1 elk'),
    PHOTOS: ('jpg jpeg jpe jfif png gif bmp svg webp heic heif cr2 nef arw dng ico raw orf rw2 tga psd ai eps emf wmf indd '
             'cdr spp'),
    AUDIO_VIDEO: ('mp3 wav wma aac flac ogg m4a amr mid midi mp4 wmv avi mov mkv mpg mpeg 3gp flv webm m4v vob'),
    EMAIL: 'eml emlx msg mbox mbx pst ost vcf ics oft nsf',
    ESIGNED: 'p7s p7m',
    ARCHIVES: 'zip zipx rar 7z arj cab tar gz tgz bz2 tbz2 xz txz lzh lha ace z',
    STRUCTURED: ('xml json jsonl yaml yml bak dbf dat mdb accdb sqlite sqlite3 sql parquet avro orc kml gml geojson '
                 'xsd rdf kmz gpx mdf ldf asc'),
    CREDENTIALS: 'p12 pfx pem key keystore jks kdbx kdb ppk cer crt der csr p8 p7b spc keychain gpg pgp ovpn',
    SYSTEM: 'db log tmp temp ini lnk dwl dwl2 swp swo crdownload part cache lock pid thumbs',
    SOURCE: ('php phtml js mjs css less scss sass ts tsx jsx py rb pl sh bash zsh java c cpp h hpp cs go rs swift kt '
             'lua ps1 vbs asp aspx jsp vue ttf otf woff woff2 eot mo po pot map'),
    PROGRAMS: 'exe msi dll sys bin com bat cmd inf apk app dmg pkg deb rpm jar scr ocx drv cpl',
    OTHER: ('vsd vsdx vss vssx vst vstx mpp mpt pub xer rup '
            # CNC and CMM inspection programs
            'nc gcode tap ngc mpf nc1 acm dmi dmis '
            # PLC projects and their exports: TIA Portal, STEP 7, Studio 5000, TwinCAT, EcoStruxure, CODESYS, CX-Programmer,
            # GX Works, B&R Automation Studio
            'zap13 zap14 zap15 zap15_1 zap16 zap17 zap18 zap19 zap20 ap13 ap14 ap15 ap15_1 ap16 ap17 ap18 ap19 ap20 '
            's7p acd projectarchive tnzip tsproj stu smc2 cxp gxw gx3 apj l5x l5k xef zef'),
}
# Engineering formats known since release 1.6.0, by category and by field. A format sits in CAD when it holds design data
# (models, drawings, exchange geometry, CAM and CAE work, electronics design, their templates and libraries); programs a machine
# or a controller runs sit in OTHER next to the CNC and PLC formats above; survey, map and measured data in STRUCTURED; macros,
# scripts and hardware description code in SOURCE; firmware images in PROGRAMS; locks, logs, backups and settings in SYSTEM.
_MORE_FORMATS = {
    CAD: (
        # Point clouds
        'b2g copc fws geoslam hrc imp lgs lgsx llt lsproj nrm pcd ply rcc ribp rwp sgp simg tdx tsf xyz zfs '
        # Mechanical CAD and PLM: NX, Solid Edge, Teamcenter, CATIA, SolidWorks, Inventor, Fusion, AutoCAD, Creo, Rhino and
        # others
        '123dx 3dmap a3s a3t abc acb ad_asm ad_drw ad_pkg ad_prt ad_smp asab asat asmdot asmprp bcz bdl bif brp cam360 '
        'catalog catfct catknowledge catmaterial catresource catshape catsystem cdt cem cgm ckd csg ctm dc3 dcd des dgm dlv '
        'dra drwdot drwprp dsco dw2 dwb dxx e2 e3 easm easmx ed edrw edrwx edz eprt eprtx exb f2d f2t f3z fcmat fctb fctl fga '
        'flbr fprj frt gh ghcluster ghuser ghx gl2 gp4 gph grb hat hcg hip hipnc hmf hol hsf ic3d icem ide idr idrz idtf ig2 '
        'imw ipj ipn isoz iv iwl ixprj jscad jwc jww kdt krp ksp l3d lfr lib4d lwo lws lxl lxo lxp m3t ma mb mi mil mld mli '
        'model mtl mxe n_b n_t off ol osb p21 p2m p2s p_b p_t pax plasticity plmxml prtdot prtprp ptn pvs pvz renv rmtl rsdoc '
        'rtex sab sbs sbsar scad scdot scs scz sda sdac sdcc sdexp sdpc sdwc sec shapr she sldblk sldbndtbt sldbomtbt sldclr '
        'sldctm sldcts slddrt sldedb sldftp sldfvt sldgtolfvt sldgtolstl sldholtbt sldhwfvt sldlfp sldlin sldmat sldnotefvt '
        'sldnotestl sldpuntbt sldrevtbt sldsffvt sldsfstl sldstd sldstl sldtbt sldweldfvt sldweldstl sldwldtbt slvs smb smg '
        'smggeom smgproj smgxml smt snp_bin snp_txt stpx stpxz stpz styxml svap svpj sza szn szx t3d t3t tcp tct tcw tcxml '
        'tdg topprj topviw u3d udf usd usda usdc usdz vc6 vfz vlm vpb vpe vpf vsp3 vx wire wldprp wrz x3db x3dv x3dz xmp_bin '
        'xmp_txt xmt xpg xv0 xv2 xv3 z3 z3asm z3drw z3prt zae zbp zbr zgl ztl '
        # Architecture, BIM, structural, building services, plant, civil, GIS and survey
        '12da 12daz 12dxml 2d 2dl 3d 3dc 3mx 3sm 4dm 4do aat acat adsk adsklib aec agi alg ang anl apc apw apwz atc atl axm '
        'axs b2k basin bdb bfx bimx bld bmd bnd btx c2 c4d cal calib calibz cc6 cck cg4 cii cit citygml cityjson cl3 '
        'classification cna cot cpixml cset cvj cvm cxl db5 db6 dc5 dfs2 dfsu dgndb dgnlib dgnws dsb dst dsz dtm dwxml dwxmz '
        'dxb dyf e2k e3a ec6 eco edr eio epjson erg esa eso etz f2k fds fez fil fth fto gbxml gdl gdt gdtf glb gldf gltf gpw '
        'gra gsf gsm gsz gtcx gwa gwb gws hbjson hcp hln hms hp2 hpg hpgl hpl hsc htri hy8 idd ideacon ideadet idearcs idgndb '
        'ids ies iez ifcxml ifczip igr imf imodel imx inpx ird itl itm ito jot la1 layer lbk lcf ldt lsa maj max mcb mdd mep '
        'mgb mgt mit mln mtr mvba mvdxml mvr mwf mys ndw nmk npl ntl nwf nwp ond onlb osw oti p2dx p3d p4d pan pca pcat pcg '
        'pd2 pec pfd pkt pla plp plt pmk pmlfnc pmlfrm pmlmac pod prd pspc pspx ptg pvdb pvi pyp qpd r2d rck rcm rcproj rdbx '
        'rdd reb rf4 rf5 rf6 rfl rft rle rolfz rs7 rs8 rs9 rsc rtd rte rvg rvm rwcx rwk rxp s2k sdnf sfa sh3d skm skx slmd '
        'smlx sofistik st7 std stf struxml stsw stz svd svl syn tbc tbd tbp tcf tez tflx tgc tsmd ttm uel uld usc vcl vgx '
        'vrmat vrmesh vrscene vso vwxp vwxw wexbim wtg xgl xin xkt xtp zep zfprj zlas zvf '
        # Manufacturing and simulation: CAM, CNC, robots, metrology, additive, sheet metal, FEA, CFD, systems, optics
        '3da 3dclip 3dp a3dcomp abq acf acph5 acs adsn aed aedt aedtz afd agdb agf ald alp amat ame amf amp anc anf anh ans '
        'apd apdl aqdb aramis arp art asmp asy atos atr bbcd bbscfg bbsflmt bcpst bdf bgd blk bof bov brep bsdf c2d ccl ccm '
        'ccmg ccmp ccmt cdat cel cfdst cft cfx cfz cgd cgns chitubox clb cmdb control control-5 control-6 control-7 control-8 '
        'control-9 cpar crv crv3d cst ctf cub5 curaprofile cwdb cxproj daf dball dbs ddx ddz defaults defaults-5 defaults-6 '
        'defaults-7 defaults-8 defaults-9 dft dgibi dgk dmt dom dpj drg dsdb dsy dtf dyn edat eddb edmpst edp ees efe els '
        'emat emcam emcx emcx-5 emcx-6 emcx-7 emcx-8 emcx-9 emesh encas engd erd erfh5 esav esp esprit evo evsn ex2 exo ezd '
        'f3dhsm-template fabbproject faro fbc fbd fbi fcd fec fedb fee feh fek ffd ffe fff ffj fins fl3 floxml flprj fmsh fmu '
        'fnf fno fph fres fsat fsp ftes full fvuns fwiz g3d gcpkg gdx ge3 geo geo_unrolled geomturbo ggd ginspect glx gpp '
        'grph gtm h3d h5m heeds hfe hfss hlm hm hmc hsmlib hstudy hstx hwascii icp iec igg implicit inr isx jcf jgf jproj kin '
        'lathepst lbrn lbrn2 ldev ldhi lkt lmd-5 lmd-6 lmd-7 lmd-8 lmd-9 lms lsf lsopt lts lys mac machine magics matamx '
        'materials materials-5 materials-6 materials-7 materials-8 materials-9 matpart mc7 mc8 mc9 mcam-content mcam-control '
        'mcam-defaults mcam-gmd mcam-lmd mcam-materials mcam-mmd mcam-operations mcam-rmd mcam-wmd mch mcp mdef mdl mec '
        'mechdat mechdb meshdat mf1 mf2 mfd mfe mfg mfr mgx millpst mmd mmd-5 mmd-6 mmd-7 mmd-8 mmd-9 mmed mnf modfem mphbin '
        'mphtxt mpi mres mrf msh2 msh4 mshdb msim mtconfig mtd mud mvj mvw mxwl nec neu ntop objdf objtf objzf oma oml op3 '
        'op4 operations operations-5 operations-6 operations-7 operations-8 operations-9 orca_filament orca_printer osav oss '
        'pdml pjx pmdb pmod pmopt pmoptz pmx pontos ppf ppp pptable pqk prs psmodel psz ptf pui pvti pvtp pvtr pvts pvtu pwi '
        'pwk pwzip q3dx qform rad ray rdk rdyn resu rfi rgx rld rlf rmd-5 rmd-6 rmd-7 rmd-8 rmd-9 rmed rmg rplt rslib rspag '
        'rssln rsstn rstp rth sbr scdoc scdocx sce scpost scprt sdy sel shl silo simh sjb slb sldd sltx slx slxp spck sppx '
        'sprj spro ssc sscp ssv stc stcx stmod stt su2 sur szplt t08 t16 t19 taf tec thf thp ths tir tl9 tls tooldb tools '
        'tools-5 top topasm topdft topmillturn toppkg topprt trb tri tritop trk ttt tzr udb udm uff unf uns unv v3m vcm vcmx '
        'vcp vcproject vcreview vct vda vgi vgl vmid vol vrml vsm vsp vtdb vtf vthb vti vtk vtkhdf vtm vtp vtr vts vtu wbt '
        'wkf wm2d wmd wmd-5 wmd-6 wmd-7 wmd-8 wmd-9 wnc wpj wrl wrp wtx wvm wvs x3d xao xdmf xfp xit xit64 xmf xmt_bin '
        'xmt_txt xov xrl zar zbf zinspect zmx zos zpr zprojx zrd '
        # Electronics and electrical design, chip and FPGA design, embedded, PLC, HMI and SCADA, test and measurement
        '7zads aaslib acp ai_sch ai_sym alk amd amlx atpack bd brd bsd bsdl bsf bsm cam ccz citi clp cml cmpcbdoc cmplib cpa '
        'cpm crs csa csb csd cspcbdoc cspp cvg cxf cydwr cysch d356 d7s dbl dblib dch dcp ddb ddc dez dgs dip dml dpa drd drl '
        'dru dsgn dsi dsn dsnwrk dxs dyr dz e3p e3s e3t e3v ebd eds edtsym edtsymx ela elibz ell elp elr elx ema emn emp ems '
        'epcb epdz epf epj eprj epro epro2 ept esch ewb ewg ewprj exc f01 f13 f18 f26 fatf fbrd fdix fn1 fsch fsm ftf fxg fz '
        'fzb fzbz fzp fzpz fzz g1 g2 g3 g4 gba gbl gbo gbp gbr gbrjob gbs gbx gd1 gdf gds gds2 gdsii ger gg1 gko gm1 gm13 '
        'gm15 gm2 gm3 gp1 gp2 gpb gprj gpt gta gtl gto gtp gts gvp gwk hardwf hkp hpdex hwh hxexp hxlib hxproj hxsd hyp ibs '
        'idz intlib ioc ipc ise kbl kicad_dbl kicad_dru kicad_httplib kicad_mod kicad_pcb kicad_pro kicad_sch kicad_sym '
        'kicad_wks knxprod lay6 lbr ld07 ld4 ld9 ldrdoc lef libpkg lis lmc lmk ln07 ln4 ln9 lpp lppz lyt mag mbadoc mbsdoc '
        'mc3 mcm mex mnb mnt mp10 mp11 mp12 mp13 mp14 ms10 ms11 ms12 ms13 ms14 ms7 ms8 ms9 mt0 ndm nepprj nivsproj nivssdf '
        'nxtgrd oa oas oasis ocn olb opj pad pcb pcb3dlib pcbdoc pcbdwf pcblib pd07 pd4 pd9 pdsclip pdsprj pfp pho plecs pnp '
        'pr5 prjcor prjemb prjfpg prjgrp prjhar prjmbd prjpcb prjscr prjx psc pscx psimsch psl pslx pswx pt07 pt4 pt9 pvlib '
        'pwb qar qpf qsys rawx reu rio rou rrb rul s1p s2p s3p s4p s7f s7l saif scfg sch schdoc schdot schlib sep seproj sht '
        'simarc sip siw slr sopcinfo spb spl7 spt ssm ssy stackup strm sul svndblib svrf sxcmp sxsch sxslb sxst t3001 tcmproj '
        'tcscopex tdr tech tewzip tia tlef tln tluplus tpj tsc tsw ucdb usl vflash vs3 vtsoproj wdp wirdoc wsp6 wspra wsprj '
        'xci xcix xco xise xln xrio xsa xyrs zw2 zw3 zw4 zw5 zw6 zw7 zw9 zwa zx1 '
        # Found by the completeness review: shipbuilding, pre and post processors, requirements and systems engineering, test
        # and quality data, regional tools
        '2dm 3dtc afu ansa appdf axe bmt bnd11 ccf cma cms cutd dcfx dck desvar dsub dwfdot dwsdot ebm ebmx epb f3prj f3sav '
        'feap ggf ghpy gnx gsb gsp gss hd11 hgdata hist hra idcl jmpprj jws krx lba lta m21 m21fm m3fm mcf mcpost mdu metadb '
        'mhydro mix mlp mode nfa nla nta nwk11 p4m pl4 ppl ptb rdsp res11 res1d rfrq rhproj rlc rnp rpk rr11 rtp sim11 sproj '
        'sra swstd sxf tcfx vds vflashpack xif xns11 ydb '
    ),
    STRUCTURED: (
        # Mechanical CAD and PLM: NX, Solid Edge, Teamcenter, CATIA, SolidWorks, Inventor, Fusion, AutoCAD, Creo, Rhino and
        # others
        'cdd icd '
        # Architecture, BIM, structural, building services, plant, civil, GIS and survey
        '3dd actm adf ags aprx atbx b3dm bcf bcfzip bil bip bln bsq cor cr5 crd crdb crx cte d11 d45 d49 d58 d81 d82 d83 d84 '
        'd85 d86 ddf ddy dem dfs0 dss dt0 dt1 dt2 e00 ecw epw ers fbk fcl fgb flt fmw fmwt fxl gaeb gan gc3 gdb gdbtable '
        'geodatabase gmg gmp gms gmw gpk gpkg gpkx gsi hgt hmr hsp idf ige ili itf jxl kss lasd ln3 loc lpk lpkx lyr lyrx '
        'mapx maxml mbtiles mdb2 mif mjf mmpk model3 mpk mpkx mpx mxd mxt nmea obx onlv osgb osm p81 p82 p83 p84 p85 p86 pagx '
        'pbf pix pmf pnts ppkx ppx pt3 pyt qgs qgz qlr qpt rd3 rnx rw5 rxl sdat sdb sdf sdr sgrd slpk smv sos sp sp3 srf '
        'style stylx sxd t00 t01 t02 t04 tab tbx tin tn3 topojson tp3 tpk tpkx tps tsj txl ubx vce vpc vrt vtpk wor x31 x50 '
        'x51 x52 x80 x81 x82 x83 x84 x85 x86 x89 x93 x94 x96 x97 xtf '
        # Manufacturing and simulation: CAM, CNC, robots, metrology, additive, sheet metal, FEA, CFD, systems, optics
        'atfx dac datx dfd dfq dfx fld grd hdf hdf5 lvm mf4 mldatx nc4 netcdf npy npz por pvd s3t ssd ssf tdm tdms x3p '
        # Electronics and electrical design, chip and FPGA design, embedded, PLC, HMI and SCADA, test and measurement
        'a2l ac0 ala arxml atf blf blif cdfx cdl cir ckt d7d dbc dspf dxd dxz edf edif edn ewnet ffs flxproj fsdb fst gbd ghw '
        'iha iid isf kcd ldsf lgh logicdata mnl net nrf nsx odx odx-c odx-cs odx-d odx-e odx-f odx-fd odx-v oil pcap pcapng '
        'pdx pnrf pqd psdata scd scl sie sin spef spi spice sr stdf svdx sw0 sxdat sxgph tdc tr0 trc tss vcd vsb vwf wdb wdf '
        'wfm wgl wir wlf wvf xdm '
        # Found by the completeness review: shipbuilding, pre and post processors, requirements and systems engineering, test
        # and quality data, regional tools
        'bag btw cine crbx czi db3 dfs1 dfs3 im7 irb jmp mcap mraw mwx ogw opju ravi txrm vc7 zs2 zvi '
    ),
    SYSTEM: (
        # Mechanical CAD and PLM: NX, Solid Edge, Teamcenter, CATIA, SolidWorks, Inventor, Fusion, AutoCAD, Creo, Rhino and
        # others
        '3dmbak ad_glp arg aws bkb bkm catnls catrsc catsettings cex d_b d_t dct dms dpv dtl gly gri ibl idx j_t jnl_txt kmp '
        'men mnx mrk mub mzp pen ptd ptw pum pwt rec rhl rml rtb rui rws s_t sac sch_txt scjournal sdw sepref ses sldcrv '
        'sldreg smgsce smgview sup swar swj syslog tbl tbr tol unt xas xlg '
        # Architecture, BIM, structural, building services, plant, civil, GIS and survey
        'aih ain aps atx audit aux bp3 bpc bpn bpw bpx cpg csf cui cuix cus db2 dcf dcl dlx dri dsd dxe ebk fbn freelist '
        'gdbindexes gdbtablx gpkg-shm gpkg-wal hdr horizon idrm ind ixs j2w jgw lax layx mlk mnc mnr more mvi mxs ovr pc2 pcp '
        'pgw plb pltcfg pmp pobjgrp pset pss qix qmd qpj rbz rrd sbk sbn sbx sde skb slog sobjgrp spx tfw tsd tsep twlink '
        'vobjgrp xbim '
        # Manufacturing and simulation: CAM, CNC, robots, metrology, additive, sheet metal, FEA, CFD, systems, optics
        '12d astk asv cnd ctx dbb echo ens f04 flm fmp foam gst gud installation ipm jou jrf lck lgw lvlps mcam-workspace '
        'mess mexa64 mexmaci64 mexw32 mexw64 mlapp mlappinstall mltbx mntr mtx odb_f openfoam orig pfs pmh prb prm proc pvcc '
        'pvsm rpy rtw rwd sea slmx slxc subvar tdms_index tea tlc toa ufr variables visit vr wbex wft '
        # Electronics and electrical design, chip and FPGA design, embedded, PLC, HMI and SCADA, test and measurement
        'aepx aliases annotation apr asd atsuo bck bgn bmm bootinfo ccxml cdslck coe cof compileinfo crf dbgdt dbk dblink dep '
        'dni dpl drf dtb emsession ewd ewt gise gpi gps gtkw harness hxcn icf idv ihc ipx jlink jrl kicad_jobset '
        'kicad_pcb-bak kicad_prl kicad_sch-bak launch layermap lnp logicsettings lss lvtest lyp m51 mbp mmi modl msk '
        'mxproject ncd nce ngd ngo nipkg nivsscr obk opt outjob p1d package pbd pbi pcbdocpreview pdsbak pdsc pil plg '
        'precompilecache prjpcbstructure pssettings qdb qdf qip qws recovery rsx rtm rva rvl sch-bak schdocpreview scu sem '
        'sgdc sld sts sud t32 tdv tse upd upf uvopt uvoptx veo vipc vsysvar wcfg wda wdd wdi wdl wdn wdr wdt wdw wdx '
        'workspace wrk wscfa wsdt xcl xda xvp zw8 '
        # Found by the completeness review: shipbuilding, pre and post processors, requirements and systems engineering, test
        # and quality data, regional tools
        'bcs bootdata bsb cdc cih cihx cmf dsp fcparam gtb hdx kop lasx lvappimg mcom mexmaca64 mlpkginstall mlv seld tncbck '
        'vipb ztf '
        # Autosave and temporary files of AutoCAD and its relatives
        'ac$ ds$ sv$ zw$ '
    ),
    SOURCE: (
        # Mechanical CAD and PLM: NX, Solid Edge, Teamcenter, CATIA, SolidWorks, Inventor, Fusion, AutoCAD, Creo, Rhino and
        # others
        'als catgscript catscript catvba catvbs dfa gha grs grx ilogicvb ivb macro mel rhi rhp rvb swb '
        # Architecture, BIM, structural, building services, plant, civil, GIS and survey
        'addin arx dvb fas lsp mns mnu pcf qml vlx '
        # Manufacturing and simulation: CAM, CNC, robots, metrology, additive, sheet metal, FEA, CFD, systems, optics
        'cfile cps cse ctl curapackage fvx glf llb lvlibp lvproj m1s mcr pci pcl pwmacro scscript urcap vim vit wbjn xctl '
        # Electronics and electrical design, chip and FPGA design, embedded, PLC, HMI and SCADA, test and measurement
        'a51 atsln can ccsproject cin cmm cproj cproject ctt cyprj cywrk dtsi emproject ewp eww fdc gel gld gvi hws ino '
        'jdebug jflash ld ldc lkr lpf lsl lvbitx lvclass lvlib mcw mtpj pdc pde pjt qsf rcpc rpl scm sct sdc sv svh sxscr tcl '
        'tdf ucf uir ulp uv2 uvmpw uvproj uvprojx va vams vh vhdl vho vi vip vo vqm xdc xjrf ys '
        # Found by the completeness review: shipbuilding, pre and post processors, requirements and systems engineering, test
        # and quality data, regional tools
        'f03 f08 f77 f90 f95 for gcomp gviweb ipynb lvsc macrhi rtexe xnode yak '
    ),
    PROGRAMS: (
        # Manufacturing and simulation: CAM, CNC, robots, metrology, additive, sheet metal, FEA, CFD, systems, optics
        'mot '
        # Electronics and electrical design, chip and FPGA design, embedded, PLC, HMI and SCADA, test and measurement
        'axf bit cyacd cyacd2 dfu dmk eep elf frf hex ihex ihx jed jic lhx mcs pof rbf rbt rta s19 s28 s37 sgo sof srec uf2 '
        'vbf '
    ),
    OTHER: (
        # Mechanical CAD and PLM: NX, Solid Edge, Teamcenter, CATIA, SolidWorks, Inventor, Fusion, AutoCAD, Creo, Rhino and
        # others
        'ad_bom c3di catraster hbk ipb kdw m_p rep sdp spw stpnc '
        # Architecture, BIM, structural, building services, plant, civil, GIS and survey
        'abs bax btl btlx bvn bvx esj est esx exf fm8 fwd gpj mcd mct mpd mpr osp pxml rpa rss smc spf tcn uni xsr xxl '
        # Manufacturing and simulation: CAM, CNC, robots, metrology, additive, sheet metal, FEA, CFD, systems, optics
        'abf apt aptsource ard bgcode bpp catnccode cbddlp cdf cix clf clfile cli cmb cnc cod cut cws din dld dmo dtx eia '
        'eosjob eosjz esi essi fmc fnc g3drem gco goo gx hd3 hd5 hnc hop hwm jbi jbr kl lcc ls m6m makerbot maple maz mb4 mb5 '
        'mcdx mctx mfp min mla mlx modx mprx mtt mw mws mzk nb nbp ncc nci ncl ncp omx openjob openjz ord pcs pgf pgmx pgx '
        'photon phz pit pm3 pnt ptp pwma pwmo pwms pwmx pws rpd s3g sl1 sl1s sli slm slreqx src srdf ssl ssp t6m tch tp tph '
        'ufp urdf urp urpx usf wl wls wza x3g xacro xcs xmcd xmcdz xmct zcode '
        # Electronics and electrical design, chip and FPGA design, embedded, PLC, HMI and SCADA, test and measurement
        'aapdf aapkg ach acx adpro afw akd al11 al12 al13 al14 al15 al15_1 al16 al17 al18 al19 al20 al21 ap10 ap11 ap12 ap21 '
        'apa awl binding bom bomdoc ccwarc ccwsln cd2 cd3 cd31 cd32 cff cha cid cim cimrt ckp cmtp compiled-library '
        'compiled-library-v3 cpf csp ctz cxob cxt dcparamsbak dmc dnl dno dnt dop dps drc drr dvp e60 e70 ecp emtp enet eob '
        'erc exob export extrep fef ff5 ffo fhx fm6 fun fwx gdc gef gfx ggfx gr7 grf gsd gse gsg gte gtw gtx gwbk hmi hmiproj '
        'hwl iom ipp isl isp iwp jam jbc jpr kas knxproj kpr lad lay lby lda ldp library lld lmd lsc mea med mer mnm movprj '
        'mpa mpnoz mrp mtp mwp mwt ncf ncm neoproj nivsseq nivsstimprof occ onw opf optix otx p1p pba pc5 pcmi pcmp pcweax '
        'pcwex pcwlx pdl pdw pdz pin pjw plcproj plf pmc pmw prw prx psb psx pt2 pva rdb rsv s5d s7dcl s7pbkp s7res sewproj '
        'slc smart smbp splcproj srr ssb stapl stil stx svf swxcf syr syscfg tcdut tcgtlo tcgvl tcio tcipo tcpou tcrmo tctlo '
        'tctto tcvis tcvmo tmc tpy tpzip tsm tszip twd twr typ u90 udt ulpr var vdz vis vlp vvm vwin vxdz wbp wcd win wld wpa '
        'wpg xbd xcr xdb xdd xfm xhw xil xld xob xpr xrf xsf xsvf xsy xti ymw ymw7 zal13 zal14 zal15 zal15_1 zal16 zal17 '
        'zal18 zal19 zal20 zal21 zap11 zap12 zap21 zm2 zwt '
        # Found by the completeness review: shipbuilding, pre and post processors, requirements and systems engineering, test
        # and quality data, regional tools
        'aird aro bpmn bui capella cxdlp demo3d doe drawio eapx edbs f3dat fmz gcd genkey ghdata graphml homer icmt igx itiff '
        'itiff64 jnb jrn jrp jsl kap lbl lbx mdj mdzip melodymodeller mmap mme mox mpj mps mpz msb mtq nlbl nxe odg opti pips '
        'pmtiles puml pvprj pzip qea qeax reqif reqifz rsw s8 sbp sci sfit shz skd skf spfx stcp tci uml vdw vdx vnd vsdm '
        'vssm vstm vsx vtestreport vtuexe vtx wup xcos xmind xpd xvr zcos zsdxz '
    ),
}
CATEGORY_OF_EXTENSION = {extension: category for groups in (_EXTENSION_GROUPS, _MORE_FORMATS)
                         for category, names in groups.items() for extension in names.split()}
FORMATS_SINCE_1_6_0 = frozenset(extension for names in _MORE_FORMATS.values() for extension in names.split())

ARCHIVE_EXTENSIONS = frozenset(_EXTENSION_GROUPS[ARCHIVES].split())
SCRIPT_LOG_EXTENSIONS = frozenset('py sh bash zsh bat cmd ps1 js rb pl log'.split())
CREDENTIAL_EXTENSIONS = frozenset(_EXTENSION_GROUPS[CREDENTIALS].split())
KEYNOTE_SIGNATURE = b'PK\x03\x04'          # a .key file that starts like this is a Keynote presentation, not a key
IMAGE_SHEET_EXTENSIONS = frozenset('jpg jpeg jpe jfif png bmp gif webp'.split())
# Formats whose text the specification can read for the language table.
TEXT_EXTRACTABLE = frozenset('pdf doc docx docm rtf odt txt md html htm xhtml xlsx xlsm ods csv tsv pptx pptm ppsx odp eml tif tiff'.split())
EXAMINED_CATEGORIES = frozenset([DOCUMENTS, SCANNED, SPREADSHEETS, PRESENTATIONS, EMAIL])

_CREDENTIAL_SUBSTRINGS = ('password', 'passwort', 'kennwort', 'credential', 'passphrase',
                          'contrasena', 'privatekey', 'apikey')
# Whole words only: 'parola' and 'parole' are Romanian for password(s); as substrings they would match words like 'comparole'.
_CREDENTIAL_TOKENS = frozenset(['passwd', 'secret', 'secrets', 'parola', 'parole'])
_CREDENTIAL_PAIRS = frozenset([('api', 'key'), ('private', 'key')])


def fold(text):
    """Lower-case text without diacritics (NFKD, combining marks removed)."""
    decomposed = unicodedata.normalize('NFKD', str(text))
    return ''.join(char for char in decomposed if not unicodedata.combining(char)).casefold()


def tokens(text):
    return re.findall(r'[a-z0-9]+', fold(text))


# Two-part names whose last suffix does not name the format: Creo numbers the saved versions of a part, an assembly, a drawing
# and its other objects (bracket.prt.12, job.mfg.3), and Fluent writes cases and meshes in HDF5 (wing.cas.h5, wing.msh.h5).
_VERSIONED_FORMATS = frozenset('prt asm drw lay mfg dgm mrk cem gph ncl tph'.split())
_HDF5_FORMATS = frozenset('cas msh'.split())


def raw_extension(name):
    """Lower-case suffix of the final name component, without the dot. A Creo version number (bracket.prt.12) or the HDF5
    suffix of a Fluent case or mesh (wing.cas.h5) yields the suffix before it."""
    path = PurePosixPath(name.replace('\\', '/'))
    suffix = path.suffix[1:].lower()
    if re.fullmatch(r'[0-9]+|h5', suffix):
        inner = PurePosixPath(path.stem).suffix[1:].lower()
        if inner in (_HDF5_FORMATS if suffix == 'h5' else _VERSIONED_FORMATS):
            return inner
    return suffix


# Volume numbers of a split archive (.001, .r01, .z01) are the only labels beyond the known formats; they cannot hold a name.
_VOLUME_LABEL = re.compile(r'\d{3}|[rz]\d{2}')


def label_of_extension(extension, multipart_part=False):
    """The one way an extension reaches an output: a known format, or '(no extension)' or '(other / irregular extension)'.

    A file-name fragment after a dot can be a person, a client or a project (J.Smith, Report ACME.acmecorp), so only the
    extensions of CATEGORY_OF_EXTENSION are ever written."""
    if not extension:
        return NO_EXTENSION
    if extension in CATEGORY_OF_EXTENSION or (multipart_part and _VOLUME_LABEL.fullmatch(extension)):
        return extension
    return IRREGULAR_EXTENSION


def extension_label(name, multipart_part=False):
    """Format label of a file name: see label_of_extension."""
    return label_of_extension(raw_extension(name), multipart_part)


def is_extension_label(value):
    """True for a label that may appear in an output: a known format, a volume number of a split archive or one of the two sentinels."""
    return isinstance(value, str) and (value in CATEGORY_OF_EXTENSION or value in (NO_EXTENSION, IRREGULAR_EXTENSION)
                                       or _VOLUME_LABEL.fullmatch(value) is not None)


LABEL_LIMIT = 60


def is_short_label(value):
    """A label the partner declares (mailbox, stage) is short and is neither an address nor a link. It must be generic: no person or client names."""
    return (isinstance(value, str) and 0 < len(value.strip()) and len(value) <= LABEL_LIMIT and '@' not in value and '://' not in value
            and not any(ord(char) < 32 for char in value))


def is_credential_name(name):
    """Extension and file-name test only. The file is never opened."""
    base = PurePosixPath(name.replace('\\', '/')).name
    extension = raw_extension(base)
    if extension in CREDENTIAL_EXTENSIONS:
        return True
    stem = fold(PurePosixPath(base).stem)
    if any(word in stem for word in _CREDENTIAL_SUBSTRINGS):
        return True
    words = re.findall(r'[a-z0-9]+', stem)
    return bool(set(words) & _CREDENTIAL_TOKENS) or any(pair in _CREDENTIAL_PAIRS for pair in zip(words, words[1:]))


def is_sensitive_path(parts):
    """True when any component of a path is hidden (starts with a dot) or credential-like by name or extension.

    The union of profiler.excluded() and is_credential_name(), with api_key, private_key and the extensions .asc, .gpg, .pgp and .ovpn.
    Only names are inspected; nothing is opened. A sensitive folder is not entered, a sensitive file is counted and hashed but never parsed."""
    from profiler import excluded          # imported here: profiler imports spec_language, which imports this module
    for part in parts:
        part = str(part)
        if part in ('', '.'):
            continue
        if part.startswith('.') or is_credential_name(part) or excluded(PurePosixPath(part)):
            return True
    return False


def is_system_name(name):
    base = PurePosixPath(name.replace('\\', '/')).name
    lowered = base.lower()
    return lowered.startswith('~$') or lowered.endswith('~') or lowered in ('thumbs.db', 'desktop.ini')


def category_of(name, pdf_scanned=False, multipart_part=False, mail_metadata=False, keynote=False):
    """Content category for a file name and the few measured facts that decide it. A .key file is a credential file unless its
    first bytes showed a Keynote presentation (keynote)."""
    extension = raw_extension(name)
    if is_credential_name(name) and not keynote:
        return CREDENTIALS
    if is_system_name(name):
        return SYSTEM
    if keynote:
        return PRESENTATIONS
    if multipart_part:
        return ARCHIVES
    if mail_metadata and extension in ('json', 'csv'):
        return EMAIL
    if extension == 'pdf':
        return SCANNED if pdf_scanned else DOCUMENTS
    return CATEGORY_OF_EXTENSION.get(extension, OTHER)


def short_category(category):
    """Chart label: the category name without its parenthetical."""
    return category.split(' (')[0]


# Page size classes, millimetres.
_SIZES = {'A4': (210.0, 297.0), 'A3': (297.0, 420.0), 'A2': (420.0, 594.0), 'A1': (594.0, 841.0),
          'A0': (841.0, 1189.0), 'letter': (215.9, 279.4), 'legal': (215.9, 355.6), 'tabloid': (279.4, 431.8)}
US_LABEL = 'US Letter / Legal / Tabloid'
OTHER_SIZE = 'other / custom size'
IMAGE_SIZE = 'image file'
SIZE_ORDER = ['A4', 'A3', 'A2', 'A1', 'A0', US_LABEL, IMAGE_SIZE, OTHER_SIZE]
A4_AREA_MM = 210.0 * 297.0
# Classes that count as a drawing sheet by size alone, and the classes that are text-page sizes.
LARGE_CLASSES = frozenset(['A3', 'A2', 'A1', 'A0', 'tabloid'])
A4_LIKE = frozenset(['A4', 'letter', 'legal'])


def size_class(width_pt, height_pt, tolerance=0.03):
    """Return (internal class, report label, larger_than_a4). Orientation does not matter."""
    short, long_side = sorted((width_pt * 25.4 / 72.0, height_pt * 25.4 / 72.0))
    best = None
    for name, (s, l) in _SIZES.items():
        if abs(short - s) / s <= tolerance and abs(long_side - l) / l <= tolerance:
            error = abs(short - s) / s + abs(long_side - l) / l
            if best is None or error < best[0]:
                best = (error, name)
    if best:
        name = best[1]
        label = US_LABEL if name in ('letter', 'legal', 'tabloid') else name
        return name, label, name in LARGE_CLASSES
    larger = short * long_side > A4_AREA_MM * (1 + tolerance) ** 2
    return 'other', OTHER_SIZE, larger


# Name keyword matching, case-insensitive and diacritic-insensitive.
@lru_cache(maxsize=4096)
def keyword_tokens(keyword):
    return tuple(tokens(keyword))


def token_sequence_match(pattern, name_tokens):
    """Whole-token match of a keyword; long single keywords also match as a token prefix."""
    pattern_tokens = keyword_tokens(pattern)
    if not pattern_tokens:
        return False
    count = len(pattern_tokens)
    for start in range(len(name_tokens) - count + 1):
        window = name_tokens[start:start + count]
        if all(w == p or (len(p) >= 5 and w.startswith(p)) for w, p in zip(window, pattern_tokens)):
            return True
    return False


def matches_any(patterns, text):
    name_tokens = tokens(text)
    return any(token_sequence_match(pattern, name_tokens) for pattern in patterns)


def default_thresholds(stage_count):
    """ceil(n/2), ceil(n/2)+1 and ceil(n/2)+2, none above the number of stages."""
    base = math.ceil(stage_count / 2)
    return [k for k in (base, base + 1, base + 2) if k <= stage_count]


# Number formats.
def count(value):
    return f'{int(value):,}'


def gigabytes(byte_count, places=2):
    return f'{byte_count / 1e9:,.{places}f}'


def gibibytes(byte_count):
    return f'{byte_count / 2 ** 30:,.1f}'


def size_text(byte_count):
    """Compact size: GB from 0.1 GB, MB from 0.1 MB, then KB or bytes."""
    if byte_count >= 1e8:
        return f'{byte_count / 1e9:,.1f} GB'
    if byte_count >= 1e5:
        return f'{byte_count / 1e6:,.1f} MB'
    if byte_count >= 1e3:
        return f'{byte_count / 1e3:,.1f} KB'
    return f'{int(byte_count)} bytes'


def binary_text(byte_count):
    """Binary size for the headline: GiB from 0.1 GiB, then MiB, KiB or bytes."""
    if byte_count >= 2 ** 30 / 10:
        return f'{byte_count / 2 ** 30:,.1f} GiB'
    if byte_count >= 2 ** 20 / 10:
        return f'{byte_count / 2 ** 20:,.1f} MiB'
    if byte_count >= 1024:
        return f'{byte_count / 1024:,.1f} KiB'
    return f'{int(byte_count)} bytes'


def round_to(value, step):
    return int(value / step + 0.5) * step


def year_range(first, last):
    return str(first) if first == last else f'{first}-{last}'
